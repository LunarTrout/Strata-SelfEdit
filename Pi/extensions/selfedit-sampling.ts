import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

export default function (pi: ExtensionAPI) {
  pi.on("before_provider_request", (event, ctx) => {
    if (!ctx.hasUI || ctx.model?.id !== "qwen4-35b-a3b-q4km" ||
        ctx.model.baseUrl?.replace(/\/$/, "") !== "http://127.0.0.1:8083/v1") return;

    const payload = event.payload;
    if (!payload || typeof payload !== "object" || !("messages" in payload)) return;

    return {
      ...payload,
      temperature: 1.0,
      top_p: 0.95,
      repetition_penalty: 1.05,
      penalty_last_n: 128,
    };
  });
}
