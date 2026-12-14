"""A short agentic episode: a seeded workspace, a task, a small tool set and an outcome check.

The model is the agent.  Every turn it replies with exactly one JSON action; the driver runs it in
the workspace and feeds the observation back.  The episode ends on {"final": ...}, on the step or
token budget, or on an unrecoverable transport error.  Grading writes the hidden fixture files into
a copy of the final workspace and runs the fixture script there, so the outcome is executed rather
than described.
"""

import base64
import hashlib
import shutil
from functools import lru_cache
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = ("read_file", "write_file", "list_dir", "run_shell")

# How long one run_shell command may take before the driver gives up on it.
#
# This was a hard-coded 25.  Trial 507a184d78fe0de198f94387 showed what that costs: its candidate
# leg answered "error: command timed out after 25 s" at steps 21 and 24, and because lean4-proof
# asks the model to install Lean and build Mathlib inside the episode -- `lake build` measured
# 779.9 s here for 1891 files -- no build could ever finish. Both legs finished with their three
# proofs untouched (p1.lean sorry=3, p2.lean sorry=3, p3.lean sorry=2) after 24 and 26 steps.
#
# Env-configurable on the same pattern as STRATA_HTTP_TIMEOUT: raise it to 900 for a cold Mathlib,
# leave the lower default for everything else so a genuinely hung command still returns promptly.
SHELL_TIMEOUT = float(os.environ.get("STRATA_SHELL_TIMEOUT", "240"))
CHECKPOINT_BYTES = 2_000_000

@lru_cache(maxsize=1)
def _episode_env():
    env=dict(os.environ)
    if os.name=="nt":
        git=shutil.which("git")
        if git:
            try:
                result=subprocess.run([git,"--exec-path"],cwd=str(Path(__file__).parent),
                                      capture_output=True,text=True,timeout=4,check=True)
                bindir=Path(result.stdout.strip()).resolve().parents[2]/"usr"/"bin"
                if (bindir/"head.exe").is_file():
                    env["PATH"]=env.get("PATH","")+os.pathsep+str(bindir)
            except (OSError,ValueError,IndexError,subprocess.SubprocessError):
                pass
    return env


SYSTEM = """You are a coding agent working alone in a sandbox directory. You act by replying with exactly one JSON object per turn, nothing else.

Available actions:
{"tool": "list_dir", "args": {"path": "."}}
{"tool": "read_file", "args": {"path": "evaler.py"}}
{"tool": "write_file", "args": {"path": "evaler.py", "content": "<complete new file content>"}}
{"tool": "run_shell", "args": {"command": "python repro.py"}}

When the task is done and verified, reply with {"final": "<one short sentence>"}.
Rules:
- one JSON object per turn, no prose outside it;
- paths are relative to the sandbox root; do not try to leave it;
- write_file replaces the whole file, so include all of it;
- run_shell uses Windows cmd.exe with a timeout. Prefer Python scripts or read_file. Bash syntax is not supported;
- diagnose before editing: read the reproduction, find the cause, then fix and re-run it.
"""


MAX_SNAPSHOT_FILE_BYTES = 200_000


def _grader_wrapper(tests_path, argv) -> str:
    """Source for a hidden-test runner that pins sys.argv before anything imports it.

    Trial c765ac1511b6da5a81331d46 failed tb-dna-assembly with `KeyError: '-q'` raised from
    inspect.py line 23 -- module-level agent code doing `seqs[key]` on sys.argv. Its workspace file was
    imported by pytest, so the flags THIS function passed became the data its script consumed. The
    failure was self-inflicted: the grader's own arguments leaked into the artefact under test.

    Pinning argv inside the runner removes that coupling for every case, not just this one, and costs
    nothing when a case has no module-level argv reader.
    """
    # `import inspect` BEFORE pytest, for a reason found rather than guessed. Trial e14457caa's
    # tb-dna-assembly failed with stdlib dataclasses importing inspect and landing in the grading temp
    # directory's own inspect.py -- an agent-written file shadowing a stdlib name, which pytest then
    # imported as if it were the standard library. Caching stdlib inspect first resolves THAT collision;
    # pre-importing a guessed list of names would have masked further ones instead of removing them, so
    # exactly one line is added and the rest stays visible.
    return ("import sys\n"
            f"sys.argv = {['run_hidden.py']!r}\n"
            "import inspect  # noqa: F401 -- order alone does not pin stdlib; -P does\n"
            "import pytest\n"
            f"raise SystemExit(pytest.main({list(argv)!r}))\n")


def _grader_argv(script) -> list:
    """Run a hidden oracle the way its author wrote it: through pytest when it defines tests.

    Found by disagreement. Three consecutive legs graded tb-chem-property as pass with an EMPTY grader
    detail while tools/repro-chem-grader.py, running the same file set under pytest, reported 1 failed.
    The cause is here: this branch executed `python run_hidden.py`, and a pytest-style file whose tests
    are decorated functions runs nothing when invoked as a script -- no test is called, exit code is 0,
    output is empty, so `passed` came back True on evidence that never existed. The recorded verdict
    was therefore vacuous rather than wrong.

    Falling back to direct execution keeps cases whose oracle is a plain script working exactly as before.
    """
    path = Path(script)
    try:
        body = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        body = ""
    if "def test_" in body or "@pytest" in body:
        return [sys.executable, "-B", "-E", "-m", "pytest", "-q", "--no-header", str(path)]
    return [sys.executable, "-B", "-E", str(path)]


def _grader_env():
    r"""Environment for a LOCAL hidden test, with every git.exe directory on PATH.

    Paid for three times: `lake new`, `lake build`, and finally the hidden tests themselves. Lake and
    pytest spawn git WITHOUT a shell, exec-style lookup does not consider a `.cmd`, and
    C:\Users\epicc\bin\git.cmd forwards to a git.exe buried under WindowsApps -- so the tool died
    with "failed to execute 'git': no such file or directory (error code: 2)".

    Reproduced rather than assumed: tools/repro-lean4-grader.py ran the oracle over trial
    4c37bcc4637aae7c84950a51's own workspace and got 5 failed / 3 passed where the trial recorded both
    legs as passing, every Lean-dependent assertion failing on that single message. So a verdict could
    hinge on whether git happened to be reachable by the grading subprocess -- a property of the
    environment, not of the model.

    Discovered by glob instead of hardcoded, because the WindowsApps folder name carries the Codex
    version and changes on every update; a hardcoded path would break silently at the next one.
    """
    env = dict(os.environ)
    extra = []
    apps = Path("C:/Program Files/WindowsApps")
    if apps.is_dir():
        for candidate in sorted(apps.glob("OpenAI.CodexPrimaryRuntime.*/dependencies/native/git/cmd")):
            if (candidate / "git.exe").is_file():
                extra.append(str(candidate))
    if extra:
        env["PATH"] = os.pathsep.join(extra + [env.get("PATH", "")])
    return env


def snapshot_files(root):
    """Return (text files, binary relative paths) for a finished episode workspace.

    Extracted into its own function so the rule is testable rather than buried in the loop, and it
    now refuses to read binaries as text. Trial 4c37bcc4637aae7c84950a51 showed why: that base leg's
    artifact came out at 267 083 497 bytes holding 7034 files, because Lean wrote .olean, .ir and .c
    build products into the workspace and each one was decoded with errors=replace -- producing about
    195 000 characters of mojibake per file where roughly forty mattered. The pre-existing size guard
    (<= 200 000 bytes) did not catch them: those files sit just UNDER the cap.

    A NUL byte in the first 8192 bytes is the test. It costs nothing on text fixtures and turns a
    267 MB artifact back into a readable one, while the hidden tests still read the real files from
    disk, so grading is unaffected by what this snapshot keeps.
    """
    out_files = {}
    binary = []
    for path in sorted(Path(root).rglob("*")):
        if not path.is_file() or path.stat().st_size > MAX_SNAPSHOT_FILE_BYTES:
            continue
        rel = str(path.relative_to(root)).replace("\\", "/")
        raw = path.read_bytes()
        if b"\x00" in raw[:8192]:
            binary.append(rel)
            continue
        out_files[rel] = raw.decode("utf-8", errors="replace")
    return out_files, binary


def _safe_path(root, rel):
    p = (root / str(rel)).resolve()
    if p != root.resolve() and root.resolve() not in p.parents:
        raise ValueError("path escapes the workspace")
    return p


def _clip(text, limit=2400):
    text = str(text)
    return text if len(text) <= limit else text[:limit] + f"\n... [{len(text) - limit} chars clipped]"


def _action(root, action, written=None):
    """One agent action.  A path that escapes the workspace is an observation, not a crash.

    Terminal-Bench tasks address files by absolute path (/app/..., the Docker WORKDIR), and
    _safe_path raises ValueError on those.  Raised, it kills the whole episode exactly the way
    PermissionError did in trial 90dcb02990abdee778fdc35c: the model never sees what it did
    wrong and the trial reports an error instead of a verdict.  Baseline 689c5f9eb74b59aa54307c01
    died on tb-huarong-dao for this reason.  Caught here it becomes a line the model can recover
    from, which is the same treatment write_file already gives a directory path.
    """
    tool = action.get("tool")
    args = action.get("args")
    if not isinstance(args, dict):
        # The model also emits a FLAT object -- {"tool": "write_file", "path": ..., "content": ...}
        # with no args wrapper at all.  Trial 8fbc0fb50c8f30c7f5423445 spent ten consecutive turns
        # on "error: write_file needs args.content as a string" before switching shapes on its own,
        # and those ten turns are the whole gap between its 20 steps / 19874 completion tokens and
        # the base leg's 4 steps / 7244.  Accepting the flat form parses what it actually writes
        # instead of arguing with it -- the same treatment _first_xml gives the XML form.
        args = {k: v for k, v in action.items() if k != "tool"}
    try:
        return _dispatch(root, tool, args, written)
    except ValueError as exc:
        return f"error: {exc}"


def _dispatch(root, tool, args, written=None):
    if tool == "list_dir":
        path = _safe_path(root, args.get("path") or ".")
        if not path.is_dir():
            return f"error: not a directory: {args.get('path')}"
        return "\n".join(sorted(p.name + ("/" if p.is_dir() else "") for p in path.iterdir())) or "(empty)"
    if tool == "read_file":
        path = _safe_path(root, args.get("path") or "")
        if not path.is_file():
            return f"error: no such file: {args.get('path')}"
        return _clip(path.read_text(encoding="utf-8", errors="replace"))
    if tool == "write_file":
        path = _safe_path(root, args.get("path") or "")
        content = args.get("content")
        if not isinstance(content, str):
            return "error: write_file needs args.content as a string"
        # _safe_path lets rel == "" or "." through (p == root.resolve() satisfies the guard),
        # so an empty path yields the workspace directory itself and write_text on a directory
        # raises PermissionError, which kills the whole episode. Trial 90dcb02990abdee778fdc35c
        # died exactly there. Turn it into an observation the model can recover from instead.
        if path.is_dir():
            return f"error: write_file path is a directory, not a file: {args.get('path')!r}"
        path.parent.mkdir(parents=True, exist_ok=True)
        # A rewrite byte-identical to what the file already held bought nothing. The expensive pass on
        # regression-2048-move-ws emitted check.py at exactly 2199 characters seven times (steps 2, 3, 6-10),
        # several with no intervening run_shell; saying so in the observation costs one line and may break
        # the loop. It is a measurement-side hint, not a change to task or oracle.
        if written is not None:
            key = str(path)
            if written.get(key) == content:
                return (f"unchanged: {args.get('path')} already held exactly these {len(content)} chars, "
                        f"so writing it again changed nothing")
            written[key] = content
        path.write_text(content, encoding="utf-8")
        return f"wrote {len(content)} chars to {args.get('path')}"
    if tool == "run_shell":
        command = args.get("command")
        if not isinstance(command, str) or not command.strip():
            return "error: run_shell needs args.command"
        try:
            # File-backed output prevents inherited pipe handles from extending the deadline.
            with tempfile.TemporaryFile() as output:
                with subprocess.Popen(command, shell=True, env=_episode_env(), cwd=str(root), stdin=subprocess.DEVNULL,
                                      stdout=output, stderr=subprocess.STDOUT) as child:
                    try:
                        code = child.wait(timeout=SHELL_TIMEOUT)
                    except subprocess.TimeoutExpired:
                        try:
                            if sys.platform == "win32":
                                subprocess.run(["taskkill.exe", "/PID", str(child.pid), "/T", "/F"],
                                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                               timeout=5, check=False)
                        except (OSError, subprocess.TimeoutExpired):
                            pass
                        finally:
                            if child.poll() is None:
                                child.kill()
                        return f"error: command timed out after {SHELL_TIMEOUT:g} s"
                output.seek(0)
                raw = output.read(65_536)
                try:
                    out = raw.decode("utf-8")
                except UnicodeDecodeError:
                    out = raw.decode("oem" if os.name=="nt" else "utf-8", errors="replace")
            return f"exit {code}\n{_clip(out)}"
        except OSError as exc:
            return f"error: {exc}"
    return f"error: unknown tool {tool!r}; use one of {', '.join(TOOLS)} or {{\"final\": ...}}"


_XML_FUNCTION = re.compile(r"<function=(\w+)>(.*?)</function>", re.DOTALL)
_XML_PARAMETER = re.compile(r"<parameter=(\w+)>(.*?)</parameter>", re.DOTALL)


def _first_xml(text):
    """Parse the tool-call format the model actually emits.

    Qwen4 replies with an XML call: <function=list_dir><parameter=path>.</parameter>
    </function>.  _first_json looks for a brace, finds none in that, and the driver answers
    'no JSON action found' -- so the episode spends steps translating between the model's
    native format and the one the harness wants.  In the tb-organization-json baseline
    (7365e8b43e59fc66755b1eff) seven of thirteen steps were 'unparsed reply' for exactly this
    reason.  That is the Execution class Terminal-Bench's own error analysis says dominates
    (24.1% of all command failures are 'executable not installed or not in PATH', paper
    section 4.5): the agent failing on the interface rather than on the task.  Parsing the
    format the model uses removes that tax instead of arguing with it.

    'content' has only its surrounding newlines removed, not its indentation, because a
    write_file body is Python source and a leading indent on the first line would be an
    IndentationError; every other parameter is stripped outright.  tools/test-xml-parser.py
    caught the difference: stripping content whole turned 'def move(...)' into a string that
    still began with a newline.
    """
    text = str(text)
    match = _XML_FUNCTION.search(text)
    if not match:
        return None
    tool = match.group(1)
    args = {}
    for name, value in _XML_PARAMETER.findall(match.group(2)):
        args[name] = value.strip("\r\n") if name == "content" else value.strip()
    if tool == "final":
        return {"final": args.get("value", match.group(2).strip())}
    return {"tool": tool, "args": args}


def _json_objects(text):
    """Every balanced JSON object in a reply, in order; _first_json is its head.

    Split out because a reply can carry more than one: trial 99fed2cd's first response was
    '{"final": "I'll start by inspecting..."}' followed by '{"tool": "list_dir", ...}', so reading only the
    head terminated the episode at step 1 while an executable action sat next to it.
    """
    text = str(text)
    for match in re.finditer(r"\{", text):
        depth, start, in_str, esc = 0, match.start(), False, False
        for i in range(start, len(text)):
            ch = text[i]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    try:
                        yield json.loads(text[start:i + 1])
                    except ValueError:
                        break


def _first_json(text):
    """The first balanced JSON object in a reply, tolerating fences and stray prose."""
    for obj in _json_objects(text):
        return obj
    return None


def _checkpoint(root, messages, step, checkpoints, blobs):
    """Keep content-addressed workspace snapshots only when requested by the caller."""
    snapshot, new_blobs = {}, {}
    remaining = CHECKPOINT_BYTES - sum(len(text.encode("utf-8")) + 64 for text in blobs.values())
    try:
        for path in sorted(root.rglob("*")):
            if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
                return
            if not path.is_file():
                continue
            if path.stat().st_size > CHECKPOINT_BYTES:
                return
            data = path.read_bytes()
            if b"\0" in data:
                return
            digest = hashlib.sha256(data).hexdigest()
            if digest not in blobs and digest not in new_blobs:
                remaining -= len(data) + 64
                if remaining < 0:
                    return
                new_blobs[digest] = data.decode("utf-8")
            snapshot[path.relative_to(root).as_posix()] = digest
    except (OSError, UnicodeError):
        return
    blobs.update(new_blobs)
    checkpoints.append({"step": step, "message_count": len(messages), "files": snapshot})


def action_matches(expected, actual):
    if isinstance(expected, dict):
        return isinstance(actual, dict) and all(key in actual and action_matches(value, actual[key])
                                                for key, value in expected.items())
    return type(expected) is type(actual) and expected == actual


def run_workspace(server, model, case, budget_tokens, step_tokens=320, max_steps=10, http=None,
                  verify=None, reasoning_effort=None, reasoning_budget_tokens=None, sampling=None):
    """Run one episode.  Returns content/usage/steps/files (the final workspace, text files only).

    `verify` is called after every generation and must confirm the identity the engine actually
    ran under; a False answer aborts the episode, so an adapter that silently dropped mid-episode
    cannot still produce a graded result.
    """
    payload = case.get("input") or {}
    task = payload.get("task") or payload.get("prompt") or ""
    files = payload.get("files") or {}
    max_steps = int(payload.get("max_steps") or max_steps)
    step_tokens = int(payload.get("step_tokens") or step_tokens)
    budget_tokens = int(budget_tokens)

    with tempfile.TemporaryDirectory(prefix="selfedit-episode-") as tmp:
        root = Path(tmp)
        for rel, content in files.items():
            path = _safe_path(root, rel)
            path.parent.mkdir(parents=True, exist_ok=True)
            text = str(content)
            # A 'b64:' prefix carries binary fixtures. Terminal-Bench tasks like rare-mineral-allocation load
            # p.npy and q.npy in their oracle, so a text-only writer makes those tasks unportable: the survey's
            # '39 portable' count assumed every fixture was text. Bytes are written unchanged.
            if text.startswith("b64:"):
                path.write_bytes(base64.b64decode(text[4:], validate=True))
            else:
                path.write_text(text, encoding="utf-8")
        messages = list(payload.get("resume_messages") or
                        [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}])
        transcript = []
        events, checkpoints, blobs = [], [], {}
        # Path -> last content written this episode, so a byte-identical rewrite can be reported as a no-op.
        written_contents = {}
        usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0,
                 "completion_tokens_details": {"reasoning_tokens": 0}}
        steps = 0
        final = None
        error = None
        finish = None
        for step in range(max_steps):
            left = budget_tokens - usage["completion_tokens"]
            if left <= 0:
                finish = "length"
                transcript.append("budget exhausted before a final answer")
                break
            if payload.get("capture_checkpoints"):
                _checkpoint(root, messages, step, checkpoints, blobs)
            body = {"model": model, "messages": messages, "max_tokens": min(step_tokens, left),
                    "temperature": 0, "top_p": 1.0, "top_k": 20, "stream": False}
            body.update(sampling or {})
            if reasoning_effort is not None:
                body["reasoning_effort"] = reasoning_effort
            if reasoning_budget_tokens:
                body["reasoning_budget_tokens"] = min(reasoning_budget_tokens, body["max_tokens"])
            status, reply = http(server, "/v1/chat/completions", body)
            steps += 1
            if status != 200:
                error = f"HTTP {status}: {reply.get('error', reply)}"
                transcript.append(error)
                break
            if verify is not None and verify() is False:
                error = "adapter proof mismatch on a workspace step"
                transcript.append(f"step {steps}: {error}")
                break
            usage_now = reply.get("usage") or {}
            usage["prompt_tokens"] += int(usage_now.get("prompt_tokens") or 0)
            usage["completion_tokens"] += int(usage_now.get("completion_tokens") or 0)
            usage["total_tokens"] += int(usage_now.get("total_tokens") or 0)
            details = usage_now.get("completion_tokens_details") or {}
            usage["completion_tokens_details"]["reasoning_tokens"] += int(details.get("reasoning_tokens") or 0)
            message = ((reply.get("choices") or [{}])[0].get("message") or {})
            content = (message.get("content") or "").strip()
            if ((reply.get("choices") or [{}])[0]).get("finish_reason") == "length":
                finish = "length"
                transcript.append(f"step {steps}: output limit exhausted")
                break
            action = _first_json(content)
            if action is None:
                action = _first_xml(content)
            # When a terminal declaration and an executable action arrive together, the action wins: the model
            # said it would inspect and also asked to inspect. Taking the declaration alone ended episodes
            # after one step, which reads as failure without evidence.
            if isinstance(action, dict) and "final" in action:
                for other in _json_objects(content):
                    if isinstance(other, dict) and "tool" in other:
                        action = other
                        break
            events.append({"step": steps, "action": action, "response": content})
            if action is None:
                # The hint used to name only the JSON shape, but the model has since produced two
                # others -- <function=name><parameter=k>v</parameter></function> (handled by
                # _first_xml) and a fenced ```python block carrying the whole body (seen at step 1
                # of trial 0d5ad4921344934a64836a93).  Naming all three costs nothing and stops the
                # driver from telling it to use a form it already left behind.
                observation = ("error: no action found. Reply with one of: a JSON object "
                               "{\"tool\": \"read_file\", \"args\": {\"path\": \"repro.py\"}}; "
                               "<function=read_file><parameter=path>repro.py</parameter></function>; "
                               "or a single fenced code block plus the write_file call that saves it.")
                messages.append({"role": "assistant", "content": content[:4000]})
                messages.append({"role": "user", "content": observation})
                transcript.append(f"step {steps}: unparsed reply {content[:200]!r}")
                continue
            if "final" in action:
                final = str(action.get("final") or "")
                transcript.append(f"step {steps}: final {final!r}")
                break
            observation = _action(root, action, written=written_contents)
            # HARNESS-SIDE LEVER, the one direction ten measurements had not touched. Every intervention
            # so far changed what the model KNOWS (task.yaml wording, an output-first lead, a stated format)
            # or what it WEIGHTS (rank-1 under cf6c700e). None made EMITTING the artifact the first act,
            # so this one does: when a case declares `input.deliverable` and no write_file has happened
            # yet, every observation carries the reminder. Derived from events rather than a counter so no
            # state needs initialising, and it switches itself off once a file is written.
            deliverable = payload.get("deliverable") if isinstance(payload, dict) else None
            wrote_any = any(isinstance(event, dict)
                            and (event.get("action") or {}).get("tool") == "write_file"
                            for event in events)
            if deliverable and action.get("tool") != "write_file" and not wrote_any:
                observation = f"{observation}\n[HINT] {deliverable} has not been written yet."
            events[-1]["observation"] = observation
            transcript.append(f"step {steps}: {action.get('tool')} -> {_clip(observation, 500)}")
            # Stop WHEN it can emit, not by urging it. Six explanations for 'builds machinery, never
            # commits' are now eliminated -- explicitness, budget, order, format specification, the edit
            # itself and persistent harness pressure (trial ef8038fa delivered its HINT five times and
            # still produced no primers.fasta). None of them changed WHEN emitting happens, so this flag
            # does: an episode with stop_after_first_write ends on the first write, leaving whatever
            # artifact exists to be graded. If that artifact is present but wrong the finding becomes
            # 'commits early and badly'; if it is absent again the stopping point precedes any action.
            # PHASE B, the structural test that separates 'never emits' from 'emits only when demanded'.
            # Seven explanations are now eliminated for the missing artifact -- explicitness, budget, order,
            # format, the edit, harness pressure and episode structure (trial 6a43761c showed the first
            # write is ALWAYS analysis code). So this asks for the artifact explicitly once the model has
            # built something. State-free like the HINT: the question is recorded on the triggering event.
            # It costs one step, which is why dna-assembly's six-step episode becomes seven.
            phase_b_done = any(isinstance(event, dict) and event.get("phase_b_asked")
                               for event in events)
            if (deliverable and payload.get("emit_after_write") and not phase_b_done
                    and action.get("tool") == "write_file"):
                events[-1]["phase_b_asked"] = True
                written = (action.get("args") or {}).get("path") or "a file"
                messages.append({"role": "assistant", "content": content[:4000]})
                messages.append({"role": "user", "content": (
                    f"You have just written {written}. Phase B: write {deliverable} now, using what you "
                    f"built. Reply with one action.")})
                transcript.append(f"step {steps}: phase B requested {deliverable}")
                continue
            if payload.get("stop_after_first_write") and action.get("tool") == "write_file":
                final = final or f"episode ended by stop_after_first_write after step {steps}"
                break
            messages.append({"role": "assistant", "content": content[:4000]})
            messages.append({"role": "user", "content": "OBSERVATION:\n" + _clip(observation)})
        else:
            transcript.append(f"stopped after {max_steps} steps without a final answer")

        out_files, binary = snapshot_files(root)
    result = {"content": "\n".join(transcript), "final": final, "steps": steps, "files": out_files,
              "events": events, "usage": usage, "error": error, "finish": finish}
    # `binary` is in scope here: it was bound inside the episode loop above. Naming it directly
    # instead of a second variable avoids a NameError on episodes with no build products, which is
    # what a first draft of this edit did.
    # Hand the live workspace to the grader. Measured, not preferred: this project's snapshot keeps
    # 102 324 text files (608 MB) while skipping 37 645 binaries, and the tree totals 7.46 GB -- so
    # carrying binaries as base64 would cost gigabytes per artifact where the earlier complaint was a
    # 267 MB one. Grading in place costs nothing extra and hands Lean an intact tree instead of a
    # half-restored one, which is what produced three 'info: stderr:' failures in the reproduction.
    result["workspace"] = str(root)
    # Record the workspace's contents WHILE THE ROOT IS ALIVE. The pairing-time listing came back [] on
    # trial 5bdac4f706a58c839ef6c34e -- the episode's temp directory is gone by then, so a reader could
    # not tell what grading had seen. This also covers what neither `files` nor `binary_skipped` records:
    # files over MAX_SNAPSHOT_FILE_BYTES are skipped on size and were previously invisible altogether.
    # Derived from the SAME walk that produced out_files and binary, so the two cannot disagree.
    # Two consecutive trials returned an empty listing here while their own snapshot -- one line apart,
    # same root, same moment -- held resources/test_molecules.json: ac250e0e8e8f3077f4df1311 with a bare
    # [] and dd1817b7eb51007f25c77ac8 still [] after the except began recording OSError. So the walk was
    # not failing; two identical expressions were seeing different trees, which is only possible if they
    # are not the same expression. Reusing one walk removes the ambiguity by construction instead of
    # adding another probe for it.
    result["workspace_listing"] = (sorted(out_files)[:200]
                                   + [f"<binary> {name}" for name in binary[:50]])
    if binary:
        # Keyed `binary_skipped`, NOT `binary_files`: pi_trial_driver.py L94/L99 fills
        # result['binary_files'] with a {name: base64} mapping and grade_workspace L434 iterates it,
        # decoding each value. Sharing the name would have handed that loop a {count, sample} dict --
        # fine on local graders, which ignore the key, and a TypeError on a container-graded episode
        # that happened to leave build products behind. Renaming costs nothing and removes the trap.
        result["binary_skipped"] = {"count": len(binary), "sample": binary[:20]}
    if payload.get("capture_checkpoints"):
        result["trajectory"] = {"messages": messages, "checkpoints": checkpoints, "blobs": blobs}
    return result


def grade_workspace(case, result):
    """Write the hidden fixture into the agent's final workspace and run the fixture script."""
    oracle = case.get("oracle") or {}
    tests = str(oracle.get("tests_code") or "")
    hidden = oracle.get("files") or {}
    environment = (case.get("input") or {}).get("environment")
    command = oracle.get("command") if environment is not None else None
    if not tests and not command:
        return False, "no oracle.tests_code or container oracle.command"
    # ignore_cleanup_errors: a lean4 leg's snapshot carries a full git checkout under .lake, whose pack
    # files are read-only, and unlinking them raised PermissionError [WinError 32] -- the whole re-grade
    # run died on cleanup rather than on grading. Found by tools/regrade-pass-only.py, not predicted.
    with tempfile.TemporaryDirectory(prefix="selfedit-grade-", ignore_cleanup_errors=True) as tmp:
        # Prefer the live workspace when it is still there; fall back to re-materialising the snapshot
        # so callers that never set `workspace` behave exactly as before. The fallback is why this is
        # additive and reversible rather than a signature change.
        live = result.get("workspace")
        in_place = bool(live) and Path(live).is_dir()
        root = Path(live) if in_place else Path(tmp)
        # `in_place` is a flag rather than a path comparison because the first draft wrote
        # Path(live) unconditionally, and tools/test-grade-in-place.py caught it: with no `workspace`
        # key that raised TypeError on None. The control earned its place on the first run.
        if not in_place:
            # Only the fallback re-materialises the snapshot. On the in-place path the files are
            # already there, which is the whole point: Lean then sees intact oleans instead of text
            # decoded with errors=replace.
            for rel, content in (result.get("files") or {}).items():
                path = _safe_path(root, rel)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(str(content), encoding="utf-8")
        if environment is not None:
            for rel, content in (result.get("binary_files") or {}).items():
                path = _safe_path(root, rel)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(base64.b64decode(content, validate=True))
        for rel, content in hidden.items():
            path = _safe_path(root, rel)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(str(content), encoding="utf-8")
        use_wrapper = bool(tests and ("def test_" in tests or "@pytest" in tests))
        if tests and (environment is not None or use_wrapper):
            script = Path(root, "run_hidden.py")
            script.write_text(tests, encoding="utf-8")
            if use_wrapper:
                Path(root, "run_grader.py").write_text(
                    _grader_wrapper(script.name, [script.name, "-q", "--no-header"]),
                    encoding="utf-8")
        if environment is not None:
            from trial_environment import EnvironmentFailure, run_command
            try:
                code, detail = run_command(environment, root, command or "python3 -I -B run_hidden.py", timeout=60)
                if code in {124, 125, 126, 127}:
                    raise EnvironmentFailure(f"container grader exit {code}: {detail.strip()[-800:]}")
                return code == 0, f"container exit {code}: {detail.strip()[-800:]}"
            except (OSError, ValueError) as exc:
                raise EnvironmentFailure(f"container grader unavailable: {exc}") from exc
        try:
            # Plain graders can enumerate their submission. Never include the grader itself.
            # Supply source via stdin (no Windows command length limit); preserve cwd imports
            # and virtual __file__ for fixtures resolving paths relative to their workspace.
            bootstrap = ("import sys, os; __file__=os.path.abspath('run_hidden.py'); "
                         "sys.argv[0]=__file__; sys.path[0]=os.getcwd(); "
                         "exec(compile(sys.stdin.buffer.read(),__file__,'exec'))")
            # `-P`, not import order: pre-importing inspect did NOT fix tb-dna-assembly. Trial
            # 2d10e626d25d1f275bf9ee00 shows `import inspect` on line 3 of run_grader.py landing in the
            # workspace's own inspect.py and raising IndexError there, because Python puts the script's
            # directory at sys.path[0] -- so the collision happens on the FIRST lookup whatever is
            # imported first. -P drops that directory from the front, which is what resolves it.
            argv = ([sys.executable, "-B", "-E", "-P", "run_grader.py"] if use_wrapper
                    else [sys.executable, "-B", "-E", "-c", bootstrap])
            run = subprocess.run(argv, cwd=str(root), input=None if use_wrapper else tests,
                                 capture_output=True, text=True, timeout=60, encoding="utf-8",
                                 errors="replace", env=_grader_env())
            detail = ((run.stdout or "") + (run.stderr or "")).strip()[-800:]
            return run.returncode == 0, detail
        except subprocess.TimeoutExpired:
            return False, "hidden tests timed out after 60 s"
        except OSError as exc:
            return False, f"could not run hidden tests: {exc}"
