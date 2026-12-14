import { mkdir, readFile, rename, writeFile } from "node:fs/promises";
import { createHash, randomUUID } from "node:crypto";
import { homedir } from "node:os";
import { join } from "node:path";

const directory = join(homedir(), ".pi", "agent", "selfedit-bindings");
const leaderPath = join(homedir(), "Desktop", "StrataPortable", "SelfEditMCP", "leader.json");
const tools = /^mcp__(?:strata[_-])?selfedit__(?:set_editor_adapter|run)$/;

function pathFor(ctx) {
  const sessionId = ctx.sessionManager.getSessionId();
  return join(directory, createHash("sha256").update(sessionId).digest("hex") + ".json");
}

function valid(value) {
  return value?.kind === "strata.selfedit.editor_binding" && value.accepted === true &&
    /^http:\/\/(?:127\.0\.0\.1|localhost):\d+$/.test(value.server_url) &&
    typeof value.model_id === "string" &&
    (value.adapter_id === null || /^[a-f0-9]{24}$/.test(value.adapter_id));
}

export default function (pi) {
  let pending;
  pi.on("tool_result", async (event, ctx) => {
    if (!ctx.hasUI || event.isError || !tools.test(event.toolName)) return;
    for (const part of event.content ?? []) {
      if (part.type !== "text") continue;
      let binding;
      try { binding = JSON.parse(part.text); } catch { continue; }
      if (!valid(binding)) continue;
      await mkdir(directory, { recursive: true });
      const path = pathFor(ctx);
      const temp = path + "." + randomUUID() + ".tmp";
      await writeFile(temp, JSON.stringify(binding), "utf8");
      await rename(temp, path);
      ctx.ui.setStatus("selfedit-adapter", "SelfEdit next: " + (binding.adapter_id ?? "off"));
      return;
    }
  });

  pi.on("before_provider_headers", async (event, ctx) => {
    pending = undefined;
    if (!ctx.hasUI || !ctx.model) return;
    let binding;
    try { binding = JSON.parse(await readFile(pathFor(ctx), "utf8")); }
    catch (error) {
      if (error?.code === "ENOENT") return;
      throw error;
    }
    if (!valid(binding) || binding.model_id !== ctx.model.id ||
        ctx.model.baseUrl?.replace(/\/v1\/?$/, "") !== binding.server_url) return;
    if (binding.adapter_id !== null) {
      let leader;
      try { leader = JSON.parse(await readFile(leaderPath, "utf8")); }
      catch (error) { if (error?.code !== "ENOENT") throw error; }
      if (leader?.trial_runtime) {
        const response = await fetch(binding.server_url + "/v1/status", { signal: AbortSignal.timeout(2500) });
        if (!response.ok || (await response.json()).trial_runtime !== leader.trial_runtime ||
            (binding.trial_runtime && binding.trial_runtime !== leader.trial_runtime)) {
          ctx.ui.setStatus("selfedit-adapter", "SelfEdit: runtime changed, using bare");
          event.headers["X-Strata-Adapter"] = "off";
          return;
        }
      }
      if (leader?.adapter_id !== binding.adapter_id) {
        // Say bare explicitly: returning without a header would leave the previous adapter implied.
        ctx.ui.setStatus("selfedit-adapter", "SelfEdit: saved candidate binding rejected");
        event.headers["X-Strata-Adapter"] = "off";
        return;
      }
    }
    const adapter = binding.adapter_id ?? "off";
    event.headers["X-Strata-Adapter"] = adapter;
    pending = { binding, adapter };
  });

  pi.on("turn_end", async (_event, ctx) => {
    if (!pending) return;
    const { binding, adapter } = pending;
    pending = undefined;
    try {
      const response = await fetch(binding.server_url + "/v1/adapter-leases", {
        signal: AbortSignal.timeout(2000),
      });
      if (!response.ok) throw new Error("HTTP " + response.status);
      const status = await response.json();
      const applied = status.applied?.adapter;
      if (applied !== adapter) throw new Error("engine reported " + String(applied));
      ctx.ui.setStatus("selfedit-adapter", "SelfEdit applied: " + adapter);
    } catch (error) {
      ctx.ui.setStatus("selfedit-adapter", "SelfEdit unconfirmed: " + adapter);
      ctx.ui.notify("SelfEdit binding could not be confirmed: " + String(error), "warning");
    }
  });
}
