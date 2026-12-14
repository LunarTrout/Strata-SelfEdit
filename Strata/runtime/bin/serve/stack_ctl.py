"""Start the engine (and optionally the gateway) fully detached from this shell's job object.

Everything started with `start` / Popen from an agent command lives inside the Windows job of that command, and the
job kills its children when the command ends — which is exactly how the engine kept vanishing mid-benchmark while
the user's own .bat had no such problem. `Win32_Process.Create` spawns through the WMI service, outside that job, so
the process outlives the caller.

    python tools/stack_ctl.py start            engine + gateway, detached
    python tools/stack_ctl.py start --engine   engine only
    python tools/stack_ctl.py stop
    python tools/stack_ctl.py status
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request

SP = r"C:\Users\epicc\Desktop\StrataPortable"
PY = os.path.join(SP, "bin", "python", "python.exe")
SERVER = os.path.join(SP, "bin", "serve", "server.py")
CFG = os.path.join(SP, "configs", "qwen262k.json")
PROXY_PY = os.path.join(SP, "proxy", "venv", "Scripts", "python.exe")
TOKENIZER = os.path.join(SP, "tokenizer", "qwen38", "hf-tokenizer.json")
DATA = os.path.join(SP, "data", "qwen")
ENGINE_CMD = os.path.join(SP, "run-engine.cmd")
GATEWAY_CMD = os.path.join(SP, "run-gateway.cmd")
LOGS = os.path.join(SP, "logs")


def _write(path: str, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(text)


def ensure_launchers() -> None:
    """Environment lives in a .cmd instead of Win32_ProcessStartup: inspectable, and it worked when the CIM
    startup instance did not."""
    _write(ENGINE_CMD, f"""@echo off
cd /d "{os.path.join(SP, 'bin')}"
"{PY}" "{SERVER}" --engine strata --config "{CFG}" --port 8080 >> "{os.path.join(LOGS, 'server-qwen.log')}" 2>&1
""")
    _write(GATEWAY_CMD, f"""@echo off
set HC_GATEWAY=1
set HC_UPSTREAM=http://127.0.0.1:8080
set HC_DATA={DATA}
set HC_HOME={SP}
set HC_WINDOW=262144
set HC_MAX_CALLS=10
set HC_MAX_ITER=12
set HC_EXEC_TIMEOUT=60
rem Telemetry defaults for the local bus; HC_OBS=0 turns it off, HC_OBS_OTLP repoints it.
set HC_OBS=1
set HC_OBS_OTLP=http://127.0.0.1:4318/v1/traces
set HC_POLICY_FILE={os.path.join(SP, 'configs', 'hc_policy.json')}
rem One data dir per session: archive/experience isolation (research/02_sessions)
set HC_SESSIONS=1
cd /d "{os.path.join(SP, 'proxy', 'src')}"
"{PROXY_PY}" -m ctxproxy.server --upstream http://127.0.0.1:8080 --engine strata --port 8096 --data "{DATA}" --tokenizer "{TOKENIZER}" >> "{os.path.join(LOGS, 'gateway.log')}" 2>&1
""")


def wmi_create(cmdline: str) -> int:
    """Create through WMI, outside this command's job. No Win32_ProcessStartup: it failed silently here."""
    ps = (f"$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create "
          f"-Arguments @{{CommandLine='{cmdline}'}}; "
          f"Write-Output ('PID ' + $r.ProcessId + ' RC ' + $r.ReturnValue)")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    text = (out.stdout or "").strip()
    if "PID" not in text:
        raise RuntimeError(f"WMI create failed: {out.stdout} {out.stderr}"[:400])
    parts = text.splitlines()[-1].split()
    rc = int(parts[-1])
    if rc != 0:
        raise RuntimeError(f"WMI ReturnValue {rc}")
    return int(parts[1])


def wait_ready(port: int, secs: int = 420) -> bool:
    """The port answers /v1/models AND can actually complete a request.

    The queue started the stack, saw /v1/models return a model id, and launched `api_conformance` — which then
    failed in 29 s. A model listing is served before the engine has warmed its kernels, so readiness has to be a
    real completion, not a catalogue read.
    """
    t0 = time.time()
    listed = False
    while time.time() - t0 < secs:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/models", timeout=3) as r:
                listed = bool((json.loads(r.read()).get("data") or [{}])[0].get("id"))
        except Exception:                                    # noqa: BLE001
            listed = False
        if listed:
            body = json.dumps({"model": "x", "max_tokens": 4,
                               "messages": [{"role": "user", "content": "ok"}]}).encode()
            req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", data=body,
                                         headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    if (json.loads(r.read()).get("choices") or [{}])[0].get("message") is not None:
                        return True
            except Exception:                                # noqa: BLE001 - not warm yet
                pass
        time.sleep(4)
    return False


def stop() -> None:
    ps = ("Get-Process strata-qwen -ErrorAction SilentlyContinue | Stop-Process -Force; "
          "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'python.exe' -and "
          "($_.CommandLine -like '*qwen262k.json*' -or ($_.CommandLine -like '*ctxproxy*' -and "
          "$_.CommandLine -like '*8096*')) } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }")
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True)
    time.sleep(4)


def status() -> dict:
    res = {}
    for port in (8080, 8096):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/models", timeout=3) as r:
                res[str(port)] = "up" if (json.loads(r.read()).get("data")) else "empty"
        except Exception as exc:                             # noqa: BLE001
            res[str(port)] = f"down ({type(exc).__name__})"
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["start", "stop", "status"])
    ap.add_argument("--engine", action="store_true", help="engine only, no gateway")
    a = ap.parse_args()

    ensure_launchers()
    if a.action == "stop":
        stop()
        print("stopped:", status())
        return 0
    if a.action == "status":
        print(status())
        return 0

    stop()
    pid = wmi_create(f'cmd.exe /c ""{ENGINE_CMD}""')
    print("engine pid", pid, "waiting ...", flush=True)
    if not wait_ready(8080):
        print("engine did not come up; see", os.path.join(LOGS, "server-qwen.log"))
        return 1
    print("engine ready")
    if a.engine:
        print(status())
        return 0

    pid = wmi_create(f'cmd.exe /c ""{GATEWAY_CMD}""')
    print("gateway pid", pid, "waiting ...", flush=True)
    ok = wait_ready(8096, 180)
    print("gateway", "ready" if ok else "did not answer; see " + os.path.join(LOGS, "gateway.log"))
    print(status())
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
