import { Type } from "@earendil-works/pi-ai";
import { mkdir, readFile, rename, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { homedir } from "node:os";
import { createHash, randomUUID } from "node:crypto";

const dir = join(homedir(), ".pi", "agent", "goals");
// Env overrides keep the same defaults; a portable root change no longer requires editing source.
const selfEditRoot = process.env.SELFEDIT_ROOT || "C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP";
const editorId = process.env.SELFEDIT_EDITOR_SESSION || "7e5451ef-bf82-4081-a4c1-3838e78fb932";
const THINKING_LOOP_GUARD_ENABLED = false;
const terminal = new Set(["passed", "failed", "invalid", "baseline", "cancelled"]);
const trialTool = /^mcp__(?:strata[_-])?selfedit__(?:submit_trial|baseline_trial|fork_workspace_trial|run)$/;
const goalPath = id => join(dir, createHash("sha256").update(id).digest("hex") + ".json");

async function read(path) {
  try { return JSON.parse(await readFile(path, "utf8")); }
  catch (error) { if (error?.code === "ENOENT") return null; throw error; }
}

async function save(path, goal) {
  await mkdir(dirname(path), { recursive: true });
  const temp = path + "." + randomUUID() + ".tmp";
  await writeFile(temp, JSON.stringify(goal, null, 2), "utf8");
  await rename(temp, path);
}

export function repeatedThinking(text) {
  const clauses = text.slice(-2400).toLowerCase().split(/[.!?\n]+/)
    .map(clause => clause.trim().replace(/\s+/g, " "))
    .filter(Boolean).slice(-16);
  if (clauses.length < 14 || new Set(clauses).size > 7) return false;
  const counts = new Map();
  for (const clause of clauses) counts.set(clause, (counts.get(clause) ?? 0) + 1);
  return [...counts].some(([clause, count]) => clause.length <= 90 && count >= 5);
}

export default function (pi) {
  let timer;
  let checking = false;
  let inFlight = false;
  let pending = Promise.resolve();
  let activeContext;
  let deliveredTrials = [];
  let loopAbort = false;
  let loopRecoveryPending = false;
  let loopRetried = false;
  let nextLoopCheck = 0;

  pi.on("message_start", () => { nextLoopCheck = 0; });
  pi.on("message_update", (event, ctx) => {
    if (!THINKING_LOOP_GUARD_ENABLED || !ctx.hasUI || ctx.model?.id !== "qwen4-35b-a3b-q4km" ||
        ctx.model.baseUrl?.replace(/\/$/, "") !== "http://127.0.0.1:8083/v1" ||
        event.message.role !== "assistant" || loopAbort) return;
    const update = event.assistantMessageEvent;
    if (update?.type !== "thinking_delta") return;
    const part = event.message.content[update.contentIndex];
    if (part?.type !== "thinking" || part.thinking.length < nextLoopCheck) return;
    nextLoopCheck = part.thinking.length + 96;
    if (!repeatedThinking(part.thinking)) return;
    loopAbort = true;
    ctx.ui.notify("Pi остановил повторяющийся фрагмент рассуждения.", "warning");
    ctx.abort();
  });
  const serialized = fn => {
    const run = pending.then(fn);
    pending = run.catch(() => {});
    return run;
  };

  // A report is not an experiment. A second progress report needs intervening work.
  pi.on("before_provider_request", async (event, ctx) => {
    if (!ctx.hasUI || !Array.isArray(event.payload?.tools)) return;
    const g = await read(goalPath(ctx.sessionManager.getSessionId()));
    if (g?.status !== "active" || !g.reportPending) return;
    const payload = event.payload;
    const tools = payload.tools.map(tool => {
      const f = tool.function ?? tool;
      if (f.name !== "pi_goal_report") return tool;
      const updated = structuredClone(tool);
      const spec = updated.function ?? updated;
      spec.description = "Only complete or blocked. For progress first perform a new non-report tool action. End the turn if waiting.";
      if (spec.parameters?.properties?.status)
        spec.parameters.properties.status = {type:"string", enum:["complete","blocked"]};
      return updated;
    });
    return {...payload, tools};
  });
  pi.on("tool_result", async (event,ctx) => {
    if (!ctx.hasUI || event.toolName === "pi_goal_report" || event.isError) return;
    await serialized(async () => {
      const path=goalPath(ctx.sessionManager.getSessionId());
      const g=await read(path);
      if (g?.status !== "active" || !g.reportPending) return;
      delete g.reportPending;
      g.repeated=0;
      await save(path,g);
    });
  });
  function updateStatus(ctx, goal) {
    if (ctx.hasUI) ctx.ui.setStatus("persistent-goal", goal ? "goal: " + goal.status : undefined);
  }

  function send(goal, extra = "") {
    inFlight = true;
    pi.sendUserMessage(
      "[Активная цель Pi] " + goal.objective + "\n" +
      "Выполни следующий конкретный шаг. Сохраняй гипотезы, результаты и ссылки на артефакты, чтобы продолжить после сжатия. " +
      "При внутреннем сбое сохрани исходный критерий, воспроизведи сбой, внеси минимальную обратимую правку и повтори контроль. " +
      "Если один путь исчерпан, проверь альтернативу в той же цели. Не отключай проверки и не выдавай смену теста за улучшение. " +
      "Статус blocked допустим только когда для любого доступного пути нужно действие пользователя. " +
      "В режиме подтверждения такой запрос сам цель не остановит. Продолжай независимую работу, не повторяй тот же запрос без новых фактов. " +
      "Для завершения или внешнего блокера вызови pi_goal_report с доказательствами. " +
      "Для SelfEdit не жди завершения пакета внутри вызова: отправь его с wait_seconds 0 и закончи ход. " + extra,
      { deliverAs: "followUp" },
    );
  }

  async function pump(ctx) {
    if (checking || inFlight || activeContext?.sessionManager.getSessionId() !== ctx.sessionManager.getSessionId() || !ctx.isIdle() || ctx.hasPendingMessages()) return;
    checking = true;
    try {
      await serialized(async () => {
        if (inFlight || activeContext?.sessionManager.getSessionId() !== ctx.sessionManager.getSessionId() || !ctx.isIdle() || ctx.hasPendingMessages()) return;
        if (loopRecoveryPending) {
          if ((await read(goalPath(ctx.sessionManager.getSessionId())))?.status !== "active") { loopRecoveryPending=false; return; }
          loopRecoveryPending = false;
          inFlight = true;
          pi.sendMessage({
            customType: "pi-thinking-loop-recovery",
            content: "Предыдущая генерация прервана из-за повторов. Продолжи последнее задание. " +
              "Если следующий проверяемый шаг уже ясен, сразу вызови нужный инструмент. " +
              "Если данных хватает, зафиксируй вывод. Когда ждёшь асинхронный результат, закончи ход.",
            display: true,
          }, { triggerTurn: true, deliverAs: "followUp" });
          return;
        }
        const path = goalPath(ctx.sessionManager.getSessionId());
        const goal = await read(path);
        if (goal?.status !== "active") return;
        let extra = goal.recovery
          ? "Незавершённое восстановление: " + goal.recovery +
            "\nВыбери действие, которое проверит причину, исправит её или даст данные по альтернативному пути. "
          : "";
        if (goal.selfEditCycle) {
          const leader = await read(join(selfEditRoot, "leader.json"));
          extra += " Текущий опубликованный родитель: " + (leader?.adapter_id ?? "bare") +
            ". Проверь соответствие редактора и родителя. Соблюдай исполняемый контракт RECURSION.md. ";
        }
        const trials = goal.trials ?? (goal.trial ? [goal.trial] : []);
        const completed = [];
        if (trials.length) {
          for (const id of trials) {
            const state = await read(join(selfEditRoot, "trials", id, "state.json"));
            if (state && terminal.has(state.status)) {
              completed.push(id);
              const hint=state.summary?.next_experiment;
              if (hint?.action) extra += "\n" + id + " [" + hint.route + "] " + hint.action;
            }
          }
          if (!completed.length) return;
          extra += "Завершились испытания: " + completed.join(", ") +
            ". Вызови trial_result для каждого и проверь обе ноги, прежде чем выбирать новую правку.";
        }
        await save(path, { ...goal, turns: (goal.turns ?? 0) + 1 });
        deliveredTrials = completed;
        send(goal, extra);
      });
    } catch (error) {
      inFlight = false;
      deliveredTrials = [];
      ctx.ui.notify("Goal: " + String(error), "error");
    } finally { checking = false; }
  }

  const goalCommand = {
    description: "Управление целью. /goal help — справка.",
    handler: async (args, ctx) => {
      const command = args.trim();
      if (command === "help") {
        ctx.ui.notify([
          "/goal <цель> или /goal set <цель> — задать цель",
          "/goal status — состояние цели и ожидаемых испытаний",
          "/goal pause — поставить цель на паузу",
          "/goal resume — возобновить цель",
          "/goal clear — очистить цель",
          "/goal skip-wait — продолжить цель без ожидания испытаний",
          "/goal handoff — показать запрос на передачу блокера",
          "/goal handoff confirm — требовать подтверждения блокера",
          "/goal handoff auto — разрешить автоматическую остановку по внешнему блокеру",
          "/goal handoff accept — подтвердить блокер",
          "/goal handoff reject — отклонить блокер",
          "cancel_trial — MCP-инструмент отмены испытания",
        ].join("\n"), "info");
        return;
      }
      const sessionId = ctx.sessionManager.getSessionId();
      const path = goalPath(sessionId);
      await serialized(async () => {
        let goal = await read(path);
        if (!command || command === "status") {
          const trials = goal?.trials ?? (goal?.trial ? [goal.trial] : []);
          const waiting = [];
          for (const id of trials) {
            const state = await read(join(selfEditRoot, "trials", id, "state.json"));
            waiting.push(`${id} · ${state?.status ?? "в очереди"}/${state?.stage ?? "—"}` +
              (state?.active_case ? ` · ${state.active_case}` : "") +
              (state?.started_at ? ` · ${Math.max(0, Math.floor(Date.now()/1000 - state.started_at))} с` : ""));
          }
          ctx.ui.notify(goal
            ? `${goal.status}: ${goal.objective} | handoff: ${goal.handoffMode ?? "confirm"}` +
              (goal.pendingHandoff ? ` | ждёт решения: ${goal.pendingHandoff.userAction}` : "") +
              (waiting.length ? "\nИспытания: " + waiting.join(", ") + "\n/goal skip-wait — продолжить чат без ожидания, /goal pause — пауза цели." : "")
            : "У этого чата пока нет цели.", "info");
          return;
        }
        if (command === "skip-wait") {
          if (!goal) return;
          const trials = goal.trials ?? (goal.trial ? [goal.trial] : []);
          if (!trials.length) return ctx.ui.notify("Цель не ждёт испытаний.", "info");
          goal.trials = [];
          goal.trial = null;
          goal.recovery = "Ожидание испытаний пропущено пользователем: " + trials.join(", ") +
            ". Продолжи независимую работу. Эти испытания могут ещё идти.";
          await save(path, goal);
          ctx.ui.notify("Ожидание снято. Испытания продолжают выполняться.", "info");
          return;
        }
        if (command === "handoff" || command.startsWith("handoff ")) {
          if (!goal) return ctx.ui.notify("У этого чата пока нет цели.", "info");
          const option = command.slice("handoff".length).trim();
          if (option === "confirm" || option === "auto") {
            goal.handoffMode = option;
          } else if (option === "accept" || option === "reject") {
            const handoff = goal.pendingHandoff;
            if (!handoff || goal.status !== "active") {
              return ctx.ui.notify("Нет ожидающего подтверждения блокера.", "info");
            }
            if (option === "accept") {
              goal.status = "blocked";
              goal.externalBlocker = handoff;
              goal.evidence = handoff.evidence;
            } else {
              goal.rejectedHandoff = handoff.userAction;
              goal.recovery = "Пользователь отклонил передачу. Продолжи доступную работу. Данные о сбое: " + handoff.evidence;
            }
            delete goal.pendingHandoff;
          } else {
            return ctx.ui.notify("handoff: " + (goal.handoffMode ?? "confirm") +
              (goal.pendingHandoff ? "\n" + JSON.stringify(goal.pendingHandoff, null, 2) : "") +
              "\nКоманды: confirm, auto, accept, reject.", "info");
          }
          await save(path, goal);
          updateStatus(ctx, goal);
          return;
        }
        if (goal?.status === "active" && !command.startsWith("set ") && command.length < 2) {
          ctx.ui.notify("Цель сохранена. Для явной замены используй /goal set <цель>.", "warning");
          return;
        }
        if (["pause", "resume", "clear"].includes(command)) {
          if (!goal) return;
          goal.status = { pause: "paused", resume: "active", clear: "cleared" }[command];
          if (command === "resume") goal.repeated = 0;
        } else {
          // /goal selfedit <text> marks a self-edit cycle explicitly; the editor session is inferred.
          const explicitCycle = command.startsWith("selfedit ");
          const objective = command.replace(/^set\s+/, "").replace(/^selfedit\s+/, "");
          const cycle = explicitCycle ? true : (goal?.selfEditCycle === true || sessionId === editorId);
          goal = { objective, status: "active", turns: 0,
            handoffMode: goal?.handoffMode ?? "confirm", selfEditCycle: cycle };
        }
        if (sessionId === editorId && goal.status === "active") {
          await save(join(selfEditRoot, "pi-selfedit", "autonomous.json"), { enabled: false });
        }
        await save(path, goal);
        updateStatus(ctx, goal);
      });
      void pump(ctx);
    },
  };
  pi.registerCommand("goal", goalCommand);
  pi.events.on("phone:goal", request => {
    const ctx = activeContext;
    if (!ctx || ctx.sessionManager.getSessionId() !== request.session) return;
    request.accepted = true;
    const notices = [];
    const ui = new Proxy(ctx.ui, {get(target,key) {
      if (key === "notify") return (text,kind) => { notices.push(text); target.notify(text,kind); };
      return Reflect.get(target,key);
    }});
    const mobile = new Proxy(ctx,{get(target,key){return key==="ui" ? ui : Reflect.get(target,key);}});
    void goalCommand.handler(request.args,mobile).then(async () => {
      const current = await read(goalPath(request.session));
      request.reply(notices.join("\n") || (current ? current.status + " · " + current.objective : "Цель отсутствует"));
    }).catch(e => request.reply(String(e)));
  });

  pi.registerTool({
    name: "pi_goal_report",
    label: "Report goal status",
    description: "Record a verified completion, an external blocker, or progress for the persistent goal of this chat.",
    parameters: Type.Object({
      status: Type.Union([Type.Literal("progress"), Type.Literal("complete"), Type.Literal("blocked")]),
      evidence: Type.String({ minLength: 1 }),
      resolved_handoff: Type.Optional(Type.Boolean({
        description: "With progress only, confirm the pending handoff is resolved and provide the successful recheck as evidence.",
      })),
      user_action: Type.Optional(Type.String({
        description: "For an external blocker only: the specific action only the user can take.",
      })),
      attempted_recovery: Type.Optional(Type.String({
        description: "What you tried within your permissions, what was observed, and why available paths still require the user.",
      })),
    }),
    async execute(_id, args, _signal, _update, ctx) {
      let breakReportLoop = false;
      let result = "This chat has no active goal.";
      await serialized(async () => {
        const path = goalPath(ctx.sessionManager.getSessionId());
        const goal = await read(path);
        if (goal?.status !== "active") return;
        const evidence = String(args.evidence ?? "").trim();
        if (!evidence || !["progress", "complete", "blocked"].includes(args.status)) {
          result = "Report a supported status and concrete evidence.";
          return;
        }
        if (args.status === "progress" && !(args.resolved_handoff && goal.pendingHandoff) && goal.reportPending) {
          goal.repeated = (goal.repeated ?? 0) + 1;
          breakReportLoop = goal.repeated >= 2 && ctx.hasUI;
          await save(path,goal);
          result = "Повтор отклонён. Сейчас выполни действие другим инструментом. Если ждёшь испытания, закончи ход без отчёта.";
          return;
        }
        const userAction = args.user_action?.trim();
        const attemptedRecovery = args.attempted_recovery?.trim();
        if (args.status === "blocked" && (!userAction || !attemptedRecovery)) {
          goal.recovery = evidence;
          await save(path, goal);
          result = "Цель остаётся активной. Внутренний сбой требует восстановления: " +
            "проверь причину, исправь и повтори исходный контроль или проверь другой доступный путь. " +
            "Для внешней остановки укажи user_action и attempted_recovery с результатами.";
          return;
        }
        if (args.status === "blocked" && goal.handoffMode !== "auto") {
          if (goal.pendingHandoff || goal.rejectedHandoff === userAction) {
            result = "Цель остаётся активной. Продолжи доступную работу и собери новые проверяемые данные.";
            return;
          }
          goal.pendingHandoff = { userAction, attemptedRecovery, evidence };
          await save(path, goal);
          if (ctx.hasUI) ctx.ui.notify("Запрошена пауза: " + userAction +
            "\n/goal handoff — подробности, /goal handoff accept или reject.", "warning");
          result = "Запрос передан пользователю. Цель остаётся активной. Продолжи независимую работу.";
          return;
        }
        if (goal.selfEditCycle && args.status === "complete") {
          result = "Цикл SelfEdit активен. После публикации подтверди привязку и продолжи с новым родителем. Для остановки есть /goal pause.";
          return;
        }
        if (args.status === "complete" && goal.pendingHandoff) {
          result = "Сначала разреши ожидающий блокер с доказательствами восстановления или дождись решения пользователя.";
          return;
        }
        goal.evidence = evidence;
        if (args.status === "progress") {
          goal.reportPending = true;
          if (args.resolved_handoff) delete goal.pendingHandoff;
          delete goal.recovery;
        } else {
          goal.status = args.status;
          delete goal.recovery;
          if (args.status === "blocked") goal.externalBlocker = { userAction, attemptedRecovery };
        }
        await save(path, goal);
        updateStatus(ctx, goal);
        result = args.status === "progress" ? "Записано. Не повторяй отчёт. Выполни следующий эксперимент или закончи ход, если он уже запущен." : "Goal " + goal.status + ": " + evidence +
          (args.status === "blocked" ? "\nТребуется действие пользователя: " + userAction : "");
      });
      if (breakReportLoop) {
        loopAbort=true;
        loopRetried=false;
        ctx.ui.notify("Goal: повтор отчётов прерван. Возвращаюсь к выполнению.", "warning");
        ctx.abort();
      }
      return {content:[{type:"text",text:result}]};
    },
  });

  pi.on("tool_result", async (event, ctx) => {
    if (event.isError || !trialTool.test(event.toolName)) return;
    for (const part of event.content ?? []) {
      if (part.type !== "text") continue;
      let payload;
      try { payload = JSON.parse(part.text); } catch { continue; }
      if (event.toolName.endsWith("__run") && payload?.kind !== "strata.selfedit.submission") continue;
      const id = payload?.trial_id;
      if (typeof id !== "string" || !/^[a-f0-9]{24}$/.test(id)) continue;
      await serialized(async () => {
        const path = goalPath(ctx.sessionManager.getSessionId());
        const goal = await read(path);
        if (goal?.status === "active") { const trials = goal.trials ?? (goal.trial ? [goal.trial] : []); await save(path, {...goal, trials:[...new Set([...trials,id])]}); }
      });
      break;
    }
  });

  pi.on("agent_settled", async (event, ctx) => {
    if (activeContext?.sessionManager.getSessionId() !== ctx.sessionManager.getSessionId()) return;
    const recover = event.aborted && loopAbort && !loopRetried;
    loopAbort = false;
    if (recover) {
      loopRetried = true;
      loopRecoveryPending = true;
      inFlight = false;
      return;
    }
    if (!event.aborted) loopRetried = false;
    await serialized(async () => {
      const path = goalPath(ctx.sessionManager.getSessionId());
      const goal = await read(path);
      if (goal?.status !== "active") return;
      if (event.aborted) {
        goal.status = "paused";
        await save(path, goal);
        updateStatus(ctx, goal);
      } else if (deliveredTrials.length) {
        const trials = goal.trials ?? (goal.trial ? [goal.trial] : []);
        await save(path, { ...goal, trial: null, trials: trials.filter(id => !deliveredTrials.includes(id)) });
      }
    });
    deliveredTrials = [];
    inFlight = false;
  });

  pi.on("session_start", async (_event, ctx) => {
    if (!ctx.hasUI) return;
    activeContext = ctx;
    updateStatus(ctx, await read(goalPath(ctx.sessionManager.getSessionId())));
    timer = setInterval(() => void pump(ctx), 2000);
  });

  pi.on("session_shutdown", () => {
    activeContext = undefined;
    loopAbort = false;
    loopRecoveryPending = false;
    loopRetried = false;
    if (timer) clearInterval(timer);
    inFlight = false;
    deliveredTrials = [];
  });
}
