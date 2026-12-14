import { spawn } from "node:child_process";
import { Type } from "@earendil-works/pi-ai";
import { lstat, mkdir, readFile, readdir, writeFile } from "node:fs/promises";
import { dirname, isAbsolute, relative, resolve, sep } from "node:path";
import { createHash } from "node:crypto";

const config = process.env.STRATA_PI_WORKSPACE && JSON.parse(process.env.STRATA_PI_WORKSPACE);

export default function (pi) {
  if (!config) return;
  const root = resolve(config.root);
  const events = [];
  let spent = 0;
  let exhausted = false;
  let stepLimitHit = false;
  const proofs = [];
  const checkpoints = [];
  const messageBlobs = {};
  const fileBlobs = {};
  let retainedBytes = 0;
  let restored = false;
  let baselineCount = 0;

  async function safePath(path, allowMissing = false) {
    if (isAbsolute(path)) throw new Error("Use a relative workspace path.");
    const target = resolve(root, path);
    const rel = relative(root, target);
    if (isAbsolute(rel) || rel === ".." || rel.startsWith(".." + sep)) {
      throw new Error("Path leaves this trial's workspace.");
    }
    let current = root;
    for (const part of rel.split(sep).filter(Boolean)) {
      if (/[<>:"|?*]|[. ]$|^(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)/i.test(part)) {
        throw new Error("Only ordinary workspace file names are supported.");
      }
      current = resolve(current, part);
      try {
        if ((await lstat(current)).isSymbolicLink()) throw new Error("Symbolic links are unavailable.");
      } catch (error) {
        if (!allowMissing || error?.code !== "ENOENT") throw error;
      }
    }
    return target;
  }

  async function save() {
    const trajectory = config.capture ? { checkpoints, message_blobs: messageBlobs, blobs: fileBlobs } : undefined;
    await writeFile(config.state, JSON.stringify({ events, exhausted, stepLimitHit, proofs, spent, trajectory }), "utf8");
  }

  async function capture(messages) {
    const files = {};
    const stagedMessages = {};
    const stagedFiles = {};
    let bytes = 0;
    function stage(value, old, next) {
      const raw = typeof value === "string" ? value : JSON.stringify(value);
      const digest = createHash("sha256").update(raw).digest("hex");
      if (!Object.hasOwn(old, digest) && !Object.hasOwn(next, digest)) {
        bytes += Buffer.byteLength(raw) + 64;
        if (retainedBytes + bytes > 2_000_000) throw new Error("Checkpoint budget exceeded.");
        next[digest] = value;
      }
      return digest;
    }
    async function visit(directory) {
      for (const entry of await readdir(directory, { withFileTypes: true })) {
        const path = resolve(directory, entry.name);
        if (entry.isDirectory()) await visit(path);
        else if (entry.isFile() && (await lstat(path)).size <= 200000) {
          const contents = await readFile(path, "utf8");
          files[relative(root, path).split(sep).join("/")] = stage(contents, fileBlobs, stagedFiles);
        } else throw new Error("Checkpoint requires regular text files within the file size limit.");
      }
    }
    try {
      const messageRefs = messages.map(message => stage(message, messageBlobs, stagedMessages));
      await visit(root);
      Object.assign(messageBlobs, stagedMessages);
      Object.assign(fileBlobs, stagedFiles);
      retainedBytes += bytes;
      checkpoints.push({ step: events.length, message_refs: messageRefs, files });
    } catch (error) {
      if (!/^(Checkpoint budget|Checkpoint requires)/.test(String(error.message))) throw error;
    }
  }

  function runCommand(command) {
    return new Promise((resolve, reject) => {
      const child = spawn(config.python, [config.environmentRunner, "--root", root,
        "--environment", JSON.stringify(config.environment)], { windowsHide: true });
      let result = "";
      child.stdout.setEncoding("utf8").on("data", chunk => { result += chunk; });
      child.stderr.setEncoding("utf8").on("data", chunk => { result += chunk; });
      child.once("error", reject);
      child.once("close", code => {
        if (code !== 0) reject(new Error(result || "Container bridge exited " + code));
        else resolve(result);
      });
      child.stdin.once("error", reject);
      child.stdin.end(command, "utf8");
    });
  }

  const prefixFile = config.prefix;
  pi.on("context", async (event) => {
    if (!prefixFile) return;
    const prefix = JSON.parse(await readFile(prefixFile, "utf8"));
    if (!restored) {
      restored = true;
      baselineCount = event.messages.length;
    }
    return { messages: [...prefix.filter(message => message.role !== "system"), ...event.messages.slice(baselineCount)] };
  });
  pi.on("context_with_system", async (event) => {
    let messages = event.messages;
    if (prefixFile) {
      const prefix = JSON.parse(await readFile(prefixFile, "utf8"));
      // The first system message contains the tool declarations and original workspace prompt.
      messages = [prefix[0], ...event.messages.slice(1)];
    }
    if (config.capture) await capture(messages);
    if (prefixFile) return { messages };
  });

  pi.registerTool({
    name: "trial_workspace",
    label: "Trial workspace",
    description: config.environment
      ? "List, read, or write files, or run a shell command in the pinned offline container. Only /workspace persists between commands."
      : "List, read, or write a text file in the task's private workspace. Write replaces the whole file.",
    parameters: Type.Object({
      op: Type.Union([Type.Literal("list"), Type.Literal("read"), Type.Literal("write"),
        ...(config.environment ? [Type.Literal("run")] : [])]),
      path: Type.Optional(Type.String()), content: Type.Optional(Type.String()),
      ...(config.environment ? { command: Type.Optional(Type.String()) } : {}),
    }),
    async execute(_id, args, _signal, _update, ctx) {
      let text;
      if (exhausted || events.length >= config.maxSteps) {
        stepLimitHit ||= events.length >= config.maxSteps;
        exhausted = true;
        await save();
        ctx.abort();
        return { content: [{ type: "text", text: "The trial tool budget is exhausted." }] };
      }
      try {
        if (args.op === "run") {
          if (!config.environment || typeof args.command !== "string" || !args.command.trim() ||
              Buffer.byteLength(args.command) > 16384) throw new Error("Provide a command up to 16 KiB.");
          text = await runCommand(args.command);
        } else {
          const path = await safePath(args.path ?? (args.op === "list" ? "." : ""), args.op === "write");
          if (args.op === "list") text = (await readdir(path)).sort().join("\n");
          else if (args.op === "read") text = (await readFile(path, "utf8")).slice(0, 100000);
          else {
            if (typeof args.content !== "string" || Buffer.byteLength(args.content) > 200000) {
              throw new Error("Write needs text content no larger than 200000 bytes.");
            }
            await mkdir(dirname(path), { recursive: true });
            await writeFile(path, args.content, "utf8");
            text = "File written.";
          }
        }
      } catch (error) { text = String(error); }
      events.push({ step: events.length + 1, action: { tool: "trial_workspace", args }, observation: text });
      await save();
      return { content: [{ type: "text", text }] };
    },
  });

  pi.on("before_provider_request", (event) => {
    const remaining = config.maxTokens - spent;
    if (remaining <= 0) throw new Error("The trial generation budget is exhausted.");
    const max = Math.min(config.stepTokens, remaining);
    const payload = { ...event.payload, max_tokens: max, reasoning_effort: config.reasoningEffort };
    delete payload.max_completion_tokens;
    if (config.reasoningBudget > 0) payload.reasoning_budget_tokens = Math.min(config.reasoningBudget, max);
    return payload;
  });
  pi.on("message_end", async (event, ctx) => {
    if (event.message.role !== "assistant") return;
    spent += event.message.usage?.output ?? 0;
    const response = await fetch(config.server + "/v1/adapter-leases", { signal: AbortSignal.timeout(3000) });
    const status = await response.json();
    const applied = response.ok ? status.applied?.adapter : null;
    proofs.push(applied ?? null);
    exhausted ||= spent >= config.maxTokens && event.message.stopReason !== "stop";
    await save();
    if (applied !== config.adapter || exhausted) ctx.abort();
  });
}
