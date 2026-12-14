"""Start a long-running local job fully detached from the calling shell.

Long generations (thousands of tokens at ~36 tok/s) must outlive the tool call that starts
them; a job started inside the shell dies with it.  This launches the child in its own
process group with no console and a log file, prints the pid and the log path, and exits.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

DETACHED_PROCESS = 0x00000008
CREATE_NEW_PROCESS_GROUP = 0x00000200
CREATE_NO_WINDOW = 0x08000000

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit("usage: detach.py <log-path> <command...>")
    log = Path(sys.argv[1])
    if not log.is_absolute():
        log = ROOT / log
    log.parent.mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[2:]
    env = dict(**__import__("os").environ)
    env.setdefault("STRATA_TRIAL_SERVER", "http://127.0.0.1:8083")
    env["PYTHONIOENCODING"] = "utf-8"
    with log.open("a", encoding="utf-8") as handle:
        handle.write(f"\n=== {subprocess.list2cmdline(cmd)}\n")
        handle.flush()
        proc = subprocess.Popen(cmd, cwd=str(ROOT), stdout=handle, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, env=env, close_fds=True,
                                creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW)
    print(f"pid={proc.pid} log={log}")


if __name__ == "__main__":
    main()
