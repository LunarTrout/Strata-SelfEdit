"""Pinned container execution for Pi trials."""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import uuid


class EnvironmentFailure(RuntimeError):
    pass


def validate_spec(spec):
    if not isinstance(spec, dict) or set(spec) - {"image", "required_tools", "command_timeout_s"}:
        raise ValueError("environment accepts image, required_tools and command_timeout_s")
    if not isinstance(spec.get("image"), str) or not re.fullmatch(
            r"(?:[a-z0-9][a-z0-9./:_-]*@)?sha256:[a-f0-9]{64}", spec["image"]):
        raise ValueError("environment.image must be a local image ID or repository digest (sha256)")
    tools = spec.get("required_tools", [])
    if not isinstance(tools, list) or not all(isinstance(t, str) and re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.+-]*", t) for t in tools):
        raise ValueError("environment.required_tools must list executable names")
    timeout = spec.get("command_timeout_s", 30)
    if type(timeout) is not int or not 1 <= timeout <= 120:
        raise ValueError("environment.command_timeout_s must be an integer from 1 to 120")


def _runtime():
    for name in ("docker", "podman"):
        if executable := shutil.which(name):
            return executable
    raise ValueError("Container trials need a working local Docker or Podman runtime")


def _container(executable, image, argv, root=None, timeout=30):
    name = "selfedit-trial-" + uuid.uuid4().hex
    cmd = [executable, "run", "--rm", "--name", name, "--pull=never",
           "--network=none", "--cap-drop=ALL", "--security-opt=no-new-privileges",
           "--read-only", "--ulimit=fsize=16777216:16777216", "--pids-limit=64", "--memory=768m", "--cpus=2",
           "--user=65534:65534", "--env=HOME=/tmp",
           "--tmpfs=/tmp:rw,nosuid,nodev,size=128m", "--entrypoint=/bin/sh"]
    if root is not None:
        source = str(Path(root).resolve(strict=True))
        if "," in source:
            raise ValueError("Workspace paths containing commas cannot be mounted")
        cmd += ["--mount", f"type=bind,src={source},dst=/workspace", "--workdir", "/workspace"]
    process = subprocess.Popen([*cmd, image, *argv], stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    output = bytearray()

    def drain():
        with process.stdout as stream:
            for chunk in iter(lambda: stream.read(4096), b""):
                output.extend(chunk[:max(0, 16384 - len(output))])

    reader = threading.Thread(target=drain, daemon=True)
    reader.start()
    try:
        code = process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
        try:
            subprocess.run([executable, "rm", "--force", name], capture_output=True, timeout=10)
        except (OSError, subprocess.TimeoutExpired):
            pass
        code = 124
    reader.join(timeout=5)
    return code, output.decode("utf-8", errors="replace")


@lru_cache(maxsize=32)
def _check(executable, image, required):
    with tempfile.TemporaryDirectory(prefix="selfedit-env-") as root:
        code, output = _container(executable, image, [
            "-c", 'set -e; : > .selfedit-write-test; for tool do command -v "$tool"; done',
            "check", *required,
        ], root, timeout=20)
    if code:
        raise ValueError(f"Environment preflight failed (exit {code}): {output[-1800:]}")


def preflight(spec, grader=None):
    validate_spec(spec)
    if grader is not None and (not isinstance(grader, str) or not grader.strip()):
        raise ValueError("oracle.command must be a non-empty shell command")
    tools = spec.get("required_tools", [])
    _check(_runtime(), spec["image"], tuple(sorted(set(tools + ([] if grader else ["python3"])))))


def run_command(spec, root, command, timeout=None):
    validate_spec(spec)
    return _container(_runtime(), spec["image"], ["-c", command], root,
                      timeout or spec.get("command_timeout_s", 30))


def workspace_snapshot(root):
    root = Path(root)
    total = 0
    files = {}
    for path in root.rglob("*"):
        info = path.lstat()
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError("Workspace contains a link")
        if stat.S_ISDIR(info.st_mode):
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_size > 16 * 1024 * 1024:
            raise ValueError("Workspace output exceeds the regular-file limit")
        total += info.st_size
        if total > 64 * 1024 * 1024 or len(files) >= 4096:
            raise ValueError("Workspace output exceeds the snapshot limit")
        files[path.relative_to(root).as_posix()] = path.read_bytes()
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--environment", required=True)
    args = parser.parse_args()
    command = sys.stdin.buffer.read(16385).decode("utf-8")
    if not command.strip() or len(command.encode()) > 16384:
        raise SystemExit("Expected a non-empty command up to 16 KiB")
    try:
        code, output = run_command(json.loads(args.environment), args.root, command)
        sys.stdout.buffer.write(f"exit {code}\n".encode() + output.encode("utf-8"))
    except (ValueError, OSError) as exc:
        sys.stdout.buffer.write(f"Environment error: {exc}".encode("utf-8"))
