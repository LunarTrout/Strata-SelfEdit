import type { ExtensionAPI } from "@mariozechner/pi-coding-agent";
import { readFile, rename, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const profile = fileURLToPath(new URL("../", import.meta.url));
const root = resolve(profile, "..");
const inbox = resolve(profile, "pending-trial.json");
const claimed = resolve(profile, "pending-trial.delivered.json");
const editorSession = "7e5451ef-bf82-4081-a4c1-3838e78fb932";
const terminal = new Set(["passed", "failed", "invalid", "baseline", "cancelled"]);

export default function (pi: ExtensionAPI) {
  let timer: ReturnType<typeof setInterval> | undefined;
  let checking = false;
  let stopped = false;

  pi.on("session_start", (_event, ctx) => {
    if (!ctx.hasUI || ctx.sessionManager.getSessionId() !== editorSession) return;
    if (pi.getThinkingLevel() !== "max") pi.setThinkingLevel("max");
    stopped = false;
    const check = async () => {
      if (checking || stopped || !ctx.isIdle() || ctx.hasPendingMessages()) return;
      checking = true;
      try {
        const { trialId } = JSON.parse(await readFile(inbox, "utf8"));
        if (typeof trialId !== "string" || !/^[a-f0-9]{24}$/.test(trialId)) return;
        const state = JSON.parse(await readFile(resolve(root, "trials", trialId, "state.json"), "utf8"));
        if (!terminal.has(state.status) || stopped || !ctx.isIdle() || ctx.hasPendingMessages()) return;
        await rename(inbox, claimed);
        try {
          pi.sendUserMessage(
            "Продолжаем в этой же сессии Pi. Вызови trial_result для " + trialId +
            ". Сверь доказательства применения отдельно для base и candidate. " +
            "Разбери результат своей правки и предложи следующий короткий тест логического перехода. " +
            "На этом ходе не продвигай и не подключай лидера.",
            { deliverAs: "followUp" },
          );
        } catch (error) {
          await writeFile(inbox, JSON.stringify({ trialId }), { flag: "wx" });
          ctx.ui.notify(String(error), "error");
        }
      } catch (error) {
        if ((error as NodeJS.ErrnoException).code !== "ENOENT") ctx.ui.notify(String(error), "error");
      } finally {
        checking = false;
      }
    };
    timer = setInterval(() => void check(), 2000);
    ctx.ui.notify("SelfEdit: ожидание результата в этой сессии Pi.", "info");
    void check();
  });

  pi.on("session_shutdown", () => {
    stopped = true;
    if (timer) clearInterval(timer);
  });
}
