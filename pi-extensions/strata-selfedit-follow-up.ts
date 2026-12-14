import { readFile, rename, writeFile } from "node:fs/promises";
import { resolve } from "node:path";

// Env overrides with identical defaults, so a portable root change needs no source edit.
const profile = process.env.SELFEDIT_ROOT
  ? resolve(process.env.SELFEDIT_ROOT, "pi-selfedit")
  : "C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/pi-selfedit";
const root = resolve(profile, "..");
const inbox = resolve(profile, "pending-trial.json");
const control = resolve(profile, "autonomous.json");
const claimed = resolve(profile, "pending-trial.delivered.json");
const editorSession = process.env.SELFEDIT_EDITOR_SESSION || "7e5451ef-bf82-4081-a4c1-3838e78fb932";
const terminal = new Set(["passed", "failed", "invalid", "baseline", "cancelled"]);
const isTrial = (id) => typeof id === "string" && /^[a-f0-9]{24}$/.test(id);

const kickoff = `Ты редактор SelfEdit в этой постоянной сессии Pi. Веди эксперимент самостоятельно. Два твоих первых sparse-адаптера проверили транспорт, но не дали улучшения. Тест 8c9144a5b41147686c6f154b подтвердил отдельные нативные Pi для обеих ног, это транспорт, не тест способности. Не продолжай перебор alpha на pipe-check как способ улучшить интеллект.
Прочитай EVALUATION.md, HERMES-SELFEDIT-RUNBOOK.md и SELFEDIT-EXPERIENCE.md из проекта SelfEditMCP. После каждого завершённого раунда дополни SELFEDIT-EXPERIENCE.md наблюдением, ссылкой на артефакт и следующим тестом; используй накопленный опыт при выборе правки. Затем возьми один наблюдаемый сбой логического перехода, выбери короткий независимый тест, сделай базовый прогон (при необходимости) и сам сформулируй, как построить обратимую правку. Сохраняй общий префикс, проверяй переход и ближайшее зависимое действие. Для изолированных текстовых прогонов используй driver pi_prompt v1, input.prompt и проверяющий. На диагностике выбирай бюджет и reasoning_effort по задаче, на переносе сравнивай при равном фактическом Max Thinking. Никаких подсказок правильного шага в испытуемом промпте.
Подавай по одному пакету через submit_trial или baseline_trial с wait_seconds: 0. После успешной постановки закончи текущий ход; расширение само вернёт результат в этот чат. Следующий ход должен прочитать результат, объяснить первое расхождение, принять или отвергнуть гипотезу и реально запустить следующий осмысленный пакет. Если два раза подряд повторяется одна техническая ошибка, остановись и назови точный блокер. Остановка вручную — /selfedit-pause. Не закрепляй кандидата вручную и не заявляй улучшение по одному тесту. Продвигать можно только после свежего переноса и регрессий.`;

export default function (pi) {
  let timer;
  let checking = false;
  let enabled = false;
  let emptyTurns = 0;

  pi.registerCommand("selfedit-start", {
    description: "Start the autonomous SelfEdit loop in the editor chat",
    handler: async (_args, ctx) => {
      if (ctx.sessionManager.getSessionId() !== editorSession) return;
      if (!ctx.isIdle()) {
        ctx.ui.notify("Дождись завершения текущего хода.", "info");
        return;
      }
      enabled = true;
      pi.setThinkingLevel("max");
      pi.sendUserMessage(kickoff);
    },
  });
  pi.registerCommand("selfedit-pause", {
    description: "Pause automatic SelfEdit continuations",
    handler: async (_args, ctx) => {
      if (ctx.sessionManager.getSessionId() !== editorSession) return;
      enabled = false;
      ctx.ui.notify("Автопродолжение SelfEdit приостановлено.", "info");
    },
  });

  pi.on("tool_result", async (event, ctx) => {
    if (!enabled || ctx.sessionManager.getSessionId() !== editorSession || event.isError) return;
    if (!/^mcp__(?:strata[_-])?selfedit__(?:submit_trial|baseline_trial|fork_workspace_trial|run)$/.test(event.toolName)) return;
    for (const part of event.content) {
      if (part.type !== "text") continue;
      let payload;
      try { payload = JSON.parse(part.text); } catch { continue; }
      if (event.toolName.endsWith("__run") && payload?.kind !== "strata.selfedit.submission") continue;
      const id = payload?.trial_id;
      if (!isTrial(id)) continue;
      try {
        await writeFile(inbox, JSON.stringify({ trialId: id }), { flag: "wx" });
        emptyTurns = 0;
        ctx.ui.notify("SelfEdit ждёт испытание " + id, "info");
      } catch (error) {
        ctx.ui.notify("Не удалось поставить результат в очередь: " + String(error), "error");
      }
      break;
    }
  });

  pi.on("session_start", async (_event, ctx) => {
    if (!ctx.hasUI || ctx.sessionManager.getSessionId() !== editorSession) return;
    pi.setThinkingLevel("max");
    const check = async () => {
      if (!enabled || checking || !ctx.isIdle() || ctx.hasPendingMessages()) return;
      checking = true;
      try {
        const { trialId } = JSON.parse(await readFile(inbox, "utf8"));
        if (!isTrial(trialId)) return;
        const state = JSON.parse(await readFile(resolve(root, "trials", trialId, "state.json"), "utf8"));
        if (!terminal.has(state.status) || !enabled || !ctx.isIdle() || ctx.hasPendingMessages()) return;
        await rename(inbox, claimed);
        try {
          pi.sendUserMessage(
            "Испытание " + trialId + " завершилось. Вызови trial_result. Проверь обе версии, " +
            "объясни, что изменилось в проверяемом шаге, обнови SELFEDIT-EXPERIENCE.md и запусти следующий оправданный короткий пакет. " +
            "Закончи ход после submit_trial с wait_seconds 0; результат вернётся сюда. " +
            "При повторном техническом сбое назови блокер. Лидера вручную не подключай.",
            { deliverAs: "followUp" },
          );
        } catch (error) {
          await writeFile(inbox, JSON.stringify({ trialId }), { flag: "wx" });
          ctx.ui.notify(String(error), "error");
        }
      } catch (error) {
        if (error?.code !== "ENOENT") {
          enabled = false;
          ctx.ui.notify(String(error), "error");
        }
      } finally {
        checking = false;
      }
    };
    timer = setInterval(() => void check(), 2000);
    try {
      const mode = JSON.parse(await readFile(control, "utf8"));
      enabled = mode.enabled === true;
      if (enabled && mode.kickoff) {
        try {
          await readFile(inbox, "utf8");
        } catch (error) {
          if (error?.code !== "ENOENT") throw error;
          await writeFile(control, JSON.stringify({ enabled: true, kickoff: false }));
          pi.sendUserMessage(kickoff, { deliverAs: "followUp" });
        }
      }
      if (enabled) void check();
    } catch (error) {
      if (error?.code !== "ENOENT") ctx.ui.notify(String(error), "error");
    }
    ctx.ui.notify("SelfEdit: /selfedit-start запускает цикл, /selfedit-pause приостанавливает.", "info");
  });

  pi.on("agent_settled", async (event, ctx) => {
    if (!enabled || ctx.sessionManager.getSessionId() !== editorSession) return;
    if (event.aborted) {
      enabled = false;
      await writeFile(control, JSON.stringify({ enabled: false }));
      return;
    }
    try {
      await readFile(inbox, "utf8");
      return;
    } catch (error) {
      if (error?.code !== "ENOENT") {
        enabled = false;
        ctx.ui.notify(String(error), "error");
        return;
      }
    }
    // Two idle analysis turns no longer kill the pilot: measuring without submitting is normal work.
    // It stops only after a long streak of nudges, so the cycle survives ordinary diagnosis stretches.
    const limit = Number(process.env.SELFEDIT_EMPTY_TURN_LIMIT || 6);
    if (++emptyTurns > limit) {
      enabled = false;
      await writeFile(control, JSON.stringify({ enabled: false }));
      ctx.ui.notify("SelfEdit приостановлен: после повторной попытки нет следующего валидного пакета.", "info");
      return;
    }
    pi.sendUserMessage(
      "Цель SelfEdit остаётся активной. Если предыдущий ход закончил анализом и без испытания, " +
      "поставь следующий короткий пакет через MCP сейчас. Если предыдущий вызов был отклонён, " +
      "исправь конкретную причину или выбери другой проверяемый тест. " +
      "Сохрани гипотезу и ожидаемое различие в SELFEDIT-EXPERIENCE.md.",
      { deliverAs: "followUp" },
    );
  });

  pi.on("session_shutdown", () => {
    enabled = false;
    if (timer) clearInterval(timer);
  });
}
