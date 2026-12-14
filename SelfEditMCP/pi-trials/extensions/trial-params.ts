import { createHash } from "node:crypto";
import { writeFileSync } from "node:fs";
import type { ExtensionAPI } from "@mariozechner/pi-coding-agent";

export default function (pi: ExtensionAPI) {
  let recorded = false;
  pi.on("before_provider_headers", (event) => {
    if (process.env.STRATA_PI_TRIAL_PARAMS) event.headers["X-Strata-SelfEdit-Trial"] = "1";
  });
  pi.on("before_provider_request", (event) => {
    const raw = process.env.STRATA_PI_TRIAL_PARAMS;
    if (!raw) throw new Error("Missing Pi trial parameters");
    const { max_tokens, reasoning_effort, reasoning_budget_tokens, sampling } = JSON.parse(raw);
    if (!Number.isInteger(max_tokens) || max_tokens < 1 || max_tokens > 60000) {
      throw new Error("Invalid Pi trial token limit");
    }
    const payload = {
      ...event.payload, max_tokens, reasoning_effort,
      ...sampling,
    };
    delete payload.max_completion_tokens;
    if (reasoning_budget_tokens > 0) payload.reasoning_budget_tokens = reasoning_budget_tokens;
    else delete payload.reasoning_budget_tokens;
    // Only the isolated trial driver supplies these. Never expose the random
    // session directory or wall clock to one arm of a comparison.
    const system = process.env.STRATA_PI_FIXED_SYSTEM;
    const trace = process.env.STRATA_PI_INPUT_TRACE;
    if (system && trace) {
      const first = payload.messages?.[0];
      if (!first || !["system", "developer"].includes(first.role)) {
        throw new Error("Cannot identify the Pi trial system message");
      }
      payload.messages = [{ ...first, content: system }, ...payload.messages.slice(1)];
      if (!recorded) {
        const input = JSON.stringify([payload.model, payload.messages, payload.tools, payload.tool_choice]);
        writeFileSync(trace, createHash("sha256").update(input).digest("hex"), {flag:"wx"});
        recorded = true;
      }
    }
    return payload;
  });
}
