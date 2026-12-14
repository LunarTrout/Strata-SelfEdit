"""Native Pi prompt episodes with a private session directory for each leg."""
import base64
import hashlib
import json
import sys
import os
import shutil
from pathlib import Path
import subprocess
import time
import uuid

ROOT = Path(__file__).resolve().parent
PROFILE = ROOT / "pi-trials"
PI = Path(os.environ.get("STRATA_PI_EXE") or Path.home() / "Desktop" / "pi-windows-x64 (1)" / "pi.exe")


def _agent_dir(server, model):
    """The profile's own baseUrl wins; only a missing model id needs an isolated copy.

    Rewriting baseUrl from the caller's argument would silently retarget a run at another engine
    (and broke smoke_pi_equivalence, whose profile deliberately points at a stub).
    """
    base = PROFILE / "models.json"
    config = json.loads(base.read_text(encoding="utf-8-sig"))
    provider = config["providers"]["selfedit"]
    if any(m.get("id") == model for m in provider.get("models", [])):
        return PROFILE, provider
    work_agent = PROFILE / "runs" / ("agent-" + hashlib.sha256(
        (server + "|" + model).encode()).hexdigest()[:12])
    (work_agent / "extensions").mkdir(parents=True, exist_ok=True)
    ids = [m.get("id") for m in provider.get("models", [])]
    if model not in ids:
        template = dict(provider["models"][0])
        template["id"] = model
        provider["models"].append(template)
    (work_agent / "models.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    for extension in (PROFILE / "extensions").glob("*.ts"):
        target = work_agent / "extensions" / extension.name
        if not target.exists():
            shutil.copy2(extension, target)
    return work_agent, provider


def run_pi_prompt(server, model, case, params, verify, expected="off"):
    session_id = str(uuid.uuid4())
    work = PROFILE / "runs" / session_id
    work.mkdir(parents=True)
    agent_dir, provider = _agent_dir(server, model)
    env = dict(os.environ, STRATA_PI_TRIAL_PARAMS=json.dumps(params))
    payload = case["input"]
    workspace = case["driver"]["id"] == "pi_workspace"
    task = payload["task"] if workspace else payload["prompt"]
    system = "Solve the supplied task and follow its output instructions."
    environment = payload.get("environment") if workspace else None
    if workspace:
        from workspace_driver import _safe_path
        files = work / "workspace"
        files.mkdir()
        for name, content in payload.get("files", {}).items():
            path = _safe_path(files, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            # Binary fixtures arrive as "b64:<base64>"; writing them as text would corrupt .npy/.pyc inputs.
            if isinstance(content, str) and content.startswith("b64:"):
                path.write_bytes(base64.b64decode(content[4:], validate=True))
            else:
                path.write_text(content, encoding="utf-8")
        state = work / "workspace.json"
        prefix_path = None
        if payload.get("resume_messages"):
            prefix_path = work / "prefix.json"
            prefix_path.write_text(json.dumps(payload["resume_messages"], ensure_ascii=False), encoding="utf-8")
        env["STRATA_PI_WORKSPACE"] = json.dumps({
            "root": str(files), "state": str(state), "server": server, "adapter": expected,
            "environment": environment, "python": sys.executable,
            "environmentRunner": str(ROOT / "trial_environment.py"),
            "maxTokens": params["max_tokens"], "stepTokens": payload.get("step_tokens", params["max_tokens"]),
            "maxSteps": payload.get("max_steps", 12), "reasoningEffort": params["reasoning_effort"],
            "reasoningBudget": params["reasoning_budget_tokens"],
            "capture": bool(payload.get("capture_checkpoints")), "prefix": str(prefix_path) if prefix_path else None,
        })
        system = "Use trial_workspace to complete the task in its private workspace. Report completion when done."
    else:
        env.pop("STRATA_PI_WORKSPACE", None)
    trace = work / "initial-input.sha256"
    env.update(STRATA_PI_FIXED_SYSTEM=system, STRATA_PI_INPUT_TRACE=str(trace))
    log = work / "events.jsonl"
    started = time.monotonic()
    try:
        with log.open("wb") as out, (work / "stderr.log").open("wb") as err:
            completed = subprocess.run(
                [str(PI), "--agent-dir", str(agent_dir), "--session-dir", str(work / "sessions"),
                 "--session-id", session_id, "--model", f"selfedit/{model}", "--offline",
                 "--no-context-files", "--no-builtin-tools", "--no-mcp",
                 "--system-prompt", system, "--mode", "json", "-p", "--", task],
                cwd=work, env=env, stdout=out, stderr=err, timeout=3600, check=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"error": str(exc), "pi_events": str(log)}
    served = verify()
    result = {"pi_events": str(log), "pi_session_id": session_id,
              "pi_session": next((str(path) for path in (work / "sessions").rglob("*.jsonl")), None),
              "elapsed_s": round(time.monotonic() - started, 3)}
    if completed.returncode or served is not True:
        return dict(result, error=f"Pi exit={completed.returncode}; adapter verified={served}")
    if not trace.is_file():
        return dict(result, error="No Pi trial input fingerprint")
    result["input_sha256"] = trace.read_text(encoding="ascii")
    messages = []
    for line in log.read_text(encoding="utf-8-sig").splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        message = event.get("message", {})
        if event.get("type") == "message_end" and message.get("role") == "assistant":
            messages.append(message)
    if workspace:
        progress = json.loads(state.read_text(encoding="utf-8")) if state.is_file() else {}
        proof = progress.get("proofs") or []
        if len(proof) != len(messages) or not proof or any(identity != expected for identity in proof):
            return dict(result, error="Workspace episode has missing or mismatched per-turn adapter proofs.")
        if environment is not None:
            from trial_environment import workspace_snapshot
            try:
                snapshot = workspace_snapshot(files)
            except (OSError, ValueError) as exc:
                return dict(result, error=f"Cannot collect trial artifacts: {exc}")
            result["files"] = {}
            result["binary_files"] = {}
            for name, data in snapshot.items():
                try:
                    result["files"][name] = data.decode("utf-8")
                except UnicodeDecodeError:
                    result["binary_files"][name] = base64.b64encode(data).decode("ascii")
        else:
            # Without a runner there is no snapshot helper: read bytes and encode only what is not text.
            result["files"] = {}
            result["binary_files"] = {}
            for path in sorted(p for p in files.rglob("*") if p.is_file()):
                data = path.read_bytes()
                try:
                    result["files"][path.relative_to(files).as_posix()] = data.decode("utf-8")
                except UnicodeDecodeError:
                    result["binary_files"][path.relative_to(files).as_posix()] = base64.b64encode(data).decode("ascii")
        result.update(steps=len(progress["events"]), events=progress["events"], turn_adapter_proofs=proof)
        if progress.get("trajectory"):
            result["trajectory"] = progress["trajectory"]
    if not messages or (not workspace and len(messages) != 1):
        return dict(result, error="Unexpected number of Pi assistant generations.")
    message = messages[-1]
    finish = message.get("stopReason")
    if workspace and progress["exhausted"]:
        result["tool_budget_exhausted"] = bool(progress.get("stepLimitHit"))
        finish = "length"
    if finish not in {"stop", "length"}:
        # Keep the cause and the tail of stderr, otherwise an abort is unactionable.
        detail = message.get("errorMessage") or message.get("error")
        tail = ""
        try:
            tail = (work / "stderr.log").read_text(encoding="utf-8", errors="replace")[-400:]
        except OSError:
            pass
        return dict(result, error=f"Pi did not reach a completed response: {finish}" +
                    (f"; {detail}" if detail else "") + (f"; stderr: {tail}" if tail.strip() else ""))
    usage = [item.get("usage") or {} for item in messages]
    return dict(result,
                content="".join(part.get("text", "") for part in message["content"] if part["type"] == "text"),
                reasoning="".join(part.get("thinking", "") for part in message["content"] if part["type"] == "thinking"),
                finish=finish,
                usage={"prompt_tokens": sum(item.get("input", 0) + item.get("cacheRead", 0) for item in usage),
                       "completion_tokens": sum(item.get("output", 0) for item in usage),
                       "total_tokens": sum(item.get("totalTokens", 0) for item in usage),
                       "completion_tokens_details": {"reasoning_tokens": sum(item.get("reasoning", 0) for item in usage)}})
