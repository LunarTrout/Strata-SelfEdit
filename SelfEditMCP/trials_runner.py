"""Run one SelfEdit trial bundle against the live Strata lease server.

The submission record (trials/<id>.json) is immutable and content-addressed.  This
process owns the mutable side: trials/<id>/state.json, per-case artifacts and, on a
pass, the content-addressed decision record that `leader.json` may reference.

Each pair runs against its declared parent and candidate, with separately verified leases.
"""
import argparse
import research_gate as research
from contextlib import contextmanager
import hashlib
import json
import math
import os
from pathlib import Path
import re
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, ProxyHandler, urlopen

ROOT = Path(__file__).resolve().parent
MAX_TEST_OUTPUT_TOKENS = 60_000
SUPPORTED_DRIVERS = {"prompt": "1", "chat": "1", "workspace": "1", "pi_prompt": "1", "pi_workspace": "1"}
SUPPORTED_GRADERS = {"exact_answer": "1", "final_line": "1", "contains": "1", "regex": "1", "numeric": "1",
                     "nonempty": "1", "python_tests": "1", "workspace_tests": "2", "workspace_action": "1"}


def encode(obj):
    return json.dumps(obj, ensure_ascii=True, allow_nan=False, sort_keys=True, separators=(",", ":"))


def record_id(payload):
    return hashlib.sha256(encode(payload).encode()).hexdigest()[:24]


def write_json(path, payload):
    path = Path(path) if not isinstance(path, Path) else path
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".%d.tmp" % os.getpid())
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


BASE_CACHE = ROOT / "trials" / "base-cache"
SAMPLING = {"temperature": 0, "top_p": 1.0, "top_k": 20}


def case_key(case, model, server):
    payload = {k: case.get(k) for k in ("driver", "input", "graders", "oracle", "max_tokens")}
    blob = json.dumps({"case": payload, "model": model, "server": server, "sampling": SAMPLING},
                      sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()


def cache_get(key, model, server):
    path = BASE_CACHE / (key + ".json")
    if not path.is_file():
        return None
    try:
        entry = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return None
    if entry.get("model") != model or entry.get("server") != server:
        return None
    result = entry.get("result")
    return result if isinstance(result, dict) and not result.get("error") else None


def cache_put(key, model, server, result, source):
    BASE_CACHE.mkdir(parents=True, exist_ok=True)
    write_json(BASE_CACHE / (key + ".json"), {"model": model, "server": server, "sampling": SAMPLING,
              "case_key": key, "source": source, "created_at": time.time(), "result": result})


def http(server, path, body=None, token=None, timeout=None, headers=None):
    # A Max-Thinking workspace episode is one long generation per step, and a
    # single step can outlast the old 300 s socket timeout. Two CAA-candidate
    # trials (49815990713ef3bee7cc727f, 8b50db8586a820b917910c26) both died at
    # exactly 300.2 s on the base leg's first request, with the engine already
    # warm, so the limit itself was the blocker. Override with
    # STRATA_HTTP_TIMEOUT; 900 s matches STRATA_HOT_DIAGNOSTIC_WAIT.
    if timeout is None:
        timeout = float(os.environ.get("STRATA_HTTP_TIMEOUT", "900"))
    merged = {"Content-Type": "application/json"}
    if token:
        merged["Authorization"] = "Bearer " + token
    if headers:
        merged.update({str(k): str(v) for k, v in headers.items()})
    data = json.dumps(body, allow_nan=False).encode() if body is not None else None
    request = Request(server.rstrip("/") + path, data, merged, method="POST" if body is not None else "GET")
    opener = build_opener(ProxyHandler({}))
    try:
        with opener.open(request, timeout=timeout) as response:
            raw = response.read()
            return response.status, (json.loads(raw) if raw else {})
    except HTTPError as exc:
        raw = exc.read()
        try:
            payload = json.loads(raw) if raw else {}
        except ValueError:
            payload = {"error": {"message": raw.decode("utf-8", "replace")}}
        return exc.code, payload


def normalize(text):
    text = re.sub(r"\s+", " ", str(text)).strip().casefold()
    return text.strip(" .,!?:;\"'`")


def answer_line(text):
    """The answer a wrapped bench case is graded on: last non-empty line, wrapper removed.

    Same rule as server._answer_line, kept here so a screening and a trial verdict mean the
    same thing: 'Final answer: 2' passes a target of '2', a truncated leg has no line at all.
    """
    lines = [line for line in str(text or "").strip().splitlines() if line.strip()]
    line = lines[-1].strip() if lines else ""
    line = re.sub(r"(?i)^\W*final\s*answer\s*[:：]\s*", "", line)
    line = re.sub(r"(?i)^\W*answer\s*[:：]\s*", "", line)
    return line.strip().strip("*_`").strip()


def normalize_answer(text):
    text = re.sub(r"\s+", " ", str(text)).strip().casefold()
    return text.strip(" .,!?:;\"'`*_()[]{}")


def first_number(text):
    match = re.search(r"[-+]?\d+(?:[.,]\d+)?", str(text).replace("\u2212", "-"))
    if not match:
        return None
    try:
        return float(match.group(0).replace(",", "."))
    except ValueError:
        return None


def extract_code(output):
    """The code a case is graded on: the first fenced block, or the whole answer when it is bare code."""
    text = str(output)
    match = re.search(r"```(?:python|py)?[ \t]*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip("\n")
    stripped = text.strip()
    return stripped if re.match(r"(def |class |import |from )", stripped) else ""


def grade(case, output, result=None):
    verdicts = []
    oracle = case.get("oracle") or {}
    for grader in case["graders"]:
        gid = grader.get("id")
        passed, detail = False, ""
        if gid == "exact_answer":
            expected = oracle.get("answer")
            if expected is None:
                passed, detail = False, "no oracle.answer"
            else:
                passed = normalize(output) == normalize(expected)
                detail = f"expected {expected!r}"
        elif gid == "final_line":
            expected = oracle.get("answer")
            line = answer_line(output)
            if expected is None:
                passed, detail = False, "no oracle.answer"
            elif not line:
                passed, detail = False, "no answer line (truncated or empty)"
            else:
                passed = normalize_answer(line) == normalize_answer(expected)
                detail = f"last line {line[:60]!r} vs {expected!r}"
        elif gid == "contains":
            expected = oracle.get("answer")
            if expected is None:
                passed, detail = False, "no oracle.answer"
            else:
                passed = research.strict_answer(output, expected)
                detail = f"legacy contains: strict final answer required {expected!r}"
        elif gid == "regex":
            pattern = oracle.get("pattern")
            try:
                passed = bool(re.search(pattern, str(output), re.IGNORECASE | re.MULTILINE))
                detail = f"pattern {pattern!r}"
            except (re.error, TypeError) as exc:
                passed, detail = False, f"bad pattern: {exc}"
        elif gid == "numeric":
            expected = oracle.get("value")
            got = first_number(output)
            tolerance = float(oracle.get("tolerance", 1e-6))
            if expected is None or got is None:
                passed, detail = False, f"expected a number, got {output!r}"
            else:
                passed = abs(got - float(expected)) <= tolerance
                detail = f"expected {expected} +- {tolerance}, got {got}"
        elif gid == "nonempty":
            passed = bool(str(output).strip())
            detail = "non-empty answer"
        elif gid == "python_tests":
            code = extract_code(output)
            tests = str(oracle.get("tests_code") or "")
            if not code:
                passed, detail = False, "no code block in the answer"
            elif not tests:
                passed, detail = False, "no tests_code fixture"
            else:
                import subprocess
                import sys
                import tempfile
                with tempfile.TemporaryDirectory(prefix="selfedit-case-") as tmp:
                    Path(tmp, "answer.py").write_text(code, encoding="utf-8")
                    Path(tmp, "test_answer.py").write_text(tests, encoding="utf-8")
                    try:
                        # A file consisting solely of uncalled test functions exits 0.
                        # Count assertions reached in the fixture, never in the answer.
                        runner = (
                            "import ast,sys\n"
                            "tree=ast.parse(open('test_answer.py',encoding='utf8').read())\n"
                            "hits=[]\n"
                            "class Count(ast.NodeTransformer):\n"
                            " def visit_Assert(self,node):\n"
                            "  return [node,ast.parse('_fixture_hits.append(1)').body[0]]\n"
                            "tree=ast.fix_missing_locations(Count().visit(tree))\n"
                            "exec(compile(tree,'test_answer.py','exec'),dict(__name__='__main__',"
                            "__file__='test_answer.py',_fixture_hits=hits))\n"
                            "print('assertions_executed='+str(len(hits)))\n"
                            "sys.exit(0 if hits else 5)\n")
                        run = subprocess.run([sys.executable, "-B", "-E", "-c", runner], cwd=tmp,
                                             capture_output=True, text=True, timeout=30)
                        passed = run.returncode == 0 and bool(re.search(
                            r"assertions_executed=[1-9][0-9]*\s*$",run.stdout or ""))
                        detail = ((run.stdout or "") + (run.stderr or "")).strip()[-600:]
                    except subprocess.TimeoutExpired:
                        passed, detail = False, "tests timed out after 30 s"
                    except OSError as exc:
                        passed, detail = False, f"could not run tests: {exc}"
        elif gid == "workspace_tests":
            if result is None:
                passed, detail = False, "no workspace result to grade"
            else:
                from workspace_driver import grade_workspace
                passed, detail = grade_workspace(case, result)
                if not passed and detail.startswith(("hidden tests timed out", "could not run hidden tests:")):
                    from trial_environment import EnvironmentFailure
                    raise EnvironmentFailure(detail)
        elif gid == "workspace_action":
            events = (result or {}).get("events") or []
            step = grader.get("step", 1)
            expected = grader.get("expected")
            actual = events[step - 1].get("action") if type(step) is int and 1 <= step <= len(events) else None
            from workspace_driver import action_matches
            passed = isinstance(expected, dict) and bool(expected) and action_matches(expected, actual)
            detail = f"step {step}: expected {expected!r}, got {actual!r}"
        else:
            detail = f"unsupported grader {gid!r}"
        verdicts.append({"id": gid, "passed": bool(passed), "detail": detail})
    return verdicts


def case_ok(verdicts):
    return bool(verdicts) and all(v["passed"] for v in verdicts)


def graded_root_listing(leg, limit: int = 40):
    """Record what the grader actually saw in the workspace it graded.

    Two frontier verdicts could not be re-derived from their artifacts. tools/repro-chem-grader.py ran
    tb-chem-property's oracle over the recorded snapshot and got 1 failed where the trial said pass, and
    lean4's both-passed behaved the same way. In both cases the artifact holds only text files while
    grading may have run against a live root holding more -- binaries skipped by snapshot_files, or files
    over the size cap. Without the listing there is nothing on disk to compare against, so the leg now
    carries it. Capped at `limit` names because lean4 episodes leave 7029 build products behind.
    """
    # Prefer the listing captured while the root was alive; fall back to reading it now. The two answer
    # different questions: workspace_listing is ground truth at episode end, while this path is what a
    # grader could reach from a stored result alone -- which is exactly how trial 5bdac4f706a58c839ef6c34e
    # produced [].
    captured = leg.get("workspace_listing")
    if isinstance(captured, list) and captured:
        return captured[:limit] + ([f"... {len(captured) - limit} more"] if len(captured) > limit else [])
    root = leg.get("workspace")
    if not root or not Path(root).is_dir():
        return []
    names = sorted(str(p.relative_to(root)).replace("\\", "/")
                   for p in Path(root).rglob("*") if p.is_file())
    return names[:limit] + ([f"... {len(names) - limit} more"] if len(names) > limit else [])


def messages_for(case):
    driver = case["driver"]["id"]
    payload = case["input"]
    if driver == "chat":
        messages = payload.get("messages")
        if not isinstance(messages, list) or not messages:
            raise ValueError("chat driver needs input.messages")
        return messages
    prompt = payload.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt driver needs input.prompt")
    return [{"role": "user", "content": prompt}]


class LeaseKeeper(threading.Thread):
    """Keeps a 10-second adapter lease alive while a case (a workspace episode) is running.

    The runner renews between cases, but an episode can run for a minute; without this thread the
    lease expires mid-episode and the engine drops the adapter before the next request."""

    def __init__(self, server, token, interval=3.0):
        super().__init__(daemon=True)
        self.server = server
        self.token = token
        self.interval = interval
        self._stop_event = threading.Event()
        self.error = None

    def run(self):
        while not self._stop_event.wait(self.interval):
            status, payload = http(self.server, "/v1/adapter-leases/renew", {"ttl_seconds": 10},
                                   self.token, timeout=10)
            if status != 200:
                self.error = f"HTTP {status}: {payload.get('error', payload)}"
                return

    def stop(self):
        self._stop_event.set()
        self.join(timeout=5)


def run_case(server, model, case, max_tokens):
    if case["driver"]["id"] == "workspace":
        from workspace_driver import run_workspace
        started = time.time()
        result = run_workspace(server, model, case, budget_tokens=int(case.get("max_tokens") or max_tokens),
                               step_tokens=int((case.get("input") or {}).get("step_tokens") or 320), http=http)
        result["elapsed_s"] = round(time.time() - started, 3)
        return result
    messages = messages_for(case)
    body = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": 0,
            "top_p": 1.0, "top_k": 20, "stream": False}
    started = time.time()
    status, payload = http(server, "/v1/chat/completions", body)
    elapsed = round(time.time() - started, 3)
    if status != 200:
        return {"error": f"HTTP {status}: {payload.get('error', payload)}", "elapsed_s": elapsed}
    choice = (payload.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    usage = payload.get("usage") or {}
    return {"content": message.get("content") or "", "reasoning": message.get("reasoning_content") or "",
            "finish": choice.get("finish_reason"), "usage": usage, "elapsed_s": elapsed}


# ---- measurement contract v2 ---------------------------------------------------
# One executor for submit_trial, quick_eval and pair_think. It answers four questions
# the old runner mixed together: what was asked (params), what actually ran (adapter echo
# on every response), how it was graded (separately, from the stored answer), and whether
# the packet can still reach its criterion (early verdict after every pair).
CONTRACT_VERSION = "2.0"
HTTP_LOG = []            # every response seen in the current leg; reset per leg
HTTP_LOG_LIMIT = 4000


def _sha256_file(path):
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]
    except OSError:
        return None


def build_identity(server, model):
    """What produced the answers: model, engine build and the server code fingerprint.

    Every cache key and every packet record carries this, so a cached leg is never reused
    across a different build (the runbook forbids stitching KV/GDN between versions).
    """
    status, payload = http(server, "/v1/status", timeout=10)
    payload = payload if isinstance(payload, dict) else {}
    serve_py = Path(os.environ.get("STRATA_SERVE_PY")
                    or (ROOT.parent / "Strata" / "runtime" / "bin" / "serve" / "server.py"))
    identity = {"model": model, "server": server, "engine": payload.get("engine"),
                "context_native": (payload.get("context") or {}).get("native"),
                "serve_sha": _sha256_file(serve_py), "status_ok": status == 200}
    runtime = payload.get("trial_runtime")
    defaults = payload.get("trial_defaults_digest")
    if status == 200 and isinstance(runtime, str) and isinstance(defaults, str) and all(
            re.fullmatch(r"[a-f0-9]{64}", digest) for digest in (runtime, defaults)):
        identity.update(trial_runtime=runtime, trial_defaults_digest=defaults)
    else:
        identity["engine_started"] = payload.get("started")
    return identity


_PROFILE = {}


def server_profile(server):
    """What the server says it can do; validated once per process."""
    if server in _PROFILE:
        return _PROFILE[server]
    status, payload = http(server, "/v1/status", timeout=10)
    payload = payload if isinstance(payload, dict) else {}
    profile = {"status_ok": status == 200,
               "max_output": payload.get("max_output_tokens")
               or (payload.get("limits") or {}).get("max_output_tokens"),
               "context": (payload.get("context") or {}).get("native"),
               "efforts": None, "selfedit": None, "engine_layer": None, "engine_width": None,
               "lease_stack_max": None, "engine": payload.get("engine")}
    for key in ("reasoning_efforts", "efforts", "reasoning_effort_values"):
        value = payload.get(key)
        if isinstance(value, list) and value:
            profile["efforts"] = value
            break
    # The adapter stack is only usable against the build whose layer and width it was fitted to.
    st, caps = http(server, "/v1/adapter-leases/capabilities", timeout=10)
    if st == 200 and isinstance(caps, dict):
        profile["selfedit"] = caps.get("engine_selfedit")
        profile["engine_layer"] = caps.get("engine_layer")
        profile["engine_width"] = caps.get("engine_width")
        profile["lease_stack_max"] = caps.get("stack_max")
        profile["factored_slots"] = caps.get("factored_slots")
    _PROFILE[server] = profile
    return profile


def adapter_compat(adapter_id, profile):
    """Whether this artifact can run on this engine: layer, width and self-edit support."""
    if not adapter_id:
        return {"ok": True, "notes": ["no adapter"]}
    profile = profile or {}
    artifact = load_json(ROOT / "adapters" / (adapter_id + ".json")) or {}
    if artifact.get("format") == "strata.output-projection.factored.v1":
        slots = profile.get("factored_slots") or {}
        notes = [] if slots else ["engine has not advertised factored slots"]
        for component in artifact.get("components") or []:
            slot = slots.get(str(component["layer"]))
            kind = "gdn" if ".ssm_out." in component["tensor"] else "qsa"
            if (not slot or component["rank"] > slot["rank"] or
                    slot.get("kind") != kind or
                    any(component[key] != slot[key] for key in ("input_dim", "output_dim"))):
                notes.append(f"{component['tensor']} rank/shape is incompatible with {slot}")
        return {"ok": not notes, "notes": notes,
                "artifact_sha": _sha256_file(ROOT / "adapters" / (adapter_id + ".json"))}
    notes = []
    ok = True
    if profile.get("selfedit") in (0, False):
        ok, _ = False, notes.append("engine reports engine_selfedit=0")
    layer = None
    match = re.search(r"blk\.(\d+)\.", str(artifact.get("tensor") or ""))
    if match:
        layer = int(match.group(1))
    if layer is not None and profile.get("engine_layer") is not None and layer != int(profile["engine_layer"]):
        ok = False
        notes.append(f"artifact layer {layer} != engine layer {profile['engine_layer']}")
    dim = artifact.get("output_dim")
    if dim is not None and profile.get("engine_width") is not None and int(dim) != int(profile["engine_width"]):
        ok = False
        notes.append(f"artifact width {dim} != engine width {profile['engine_width']}")
    return {"ok": ok, "layer": layer, "width": dim, "notes": notes,
            "artifact_sha": _sha256_file(ROOT / "adapters" / (adapter_id + ".json"))}


TRIAL_SAMPLING = {**SAMPLING, "min_p": 0.0, "presence_penalty": 0.0,
                  "frequency_penalty": 0.0, "repetition_penalty": 1.0, "penalty_last_n": 0}
SAMPLING_RANGES = {
    "temperature": (0, math.inf), "top_p": (0, 1), "top_k": (1, 64),
    "min_p": (0, 1), "presence_penalty": (0, math.inf),
    "frequency_penalty": (0, math.inf), "repetition_penalty": (0, math.inf),
    "penalty_last_n": (0, math.inf), "seed": (1, 2**31 - 1),
}


def sampling_overrides(spec):
    if not isinstance(spec, dict):
        raise ValueError("sampling must be an object")
    for key, value in spec.items():
        if key not in SAMPLING_RANGES:
            raise ValueError(f"unknown sampling option {key!r}")
        lower, upper = SAMPLING_RANGES[key]
        integral = key in {"top_k", "penalty_last_n", "seed"}
        if (type(value) not in ((int,) if integral else (int, float))
                or not lower <= value <= upper or abs(value) == math.inf
                or (key in {"top_p", "repetition_penalty"} and value == 0)):
            raise ValueError(f"invalid sampling.{key}={value!r}")
    return spec


def effective_params(case, packet, profile=None):
    """Effective generation parameters, validated instead of assumed.

    Nothing is silently shortened: a packet that asks for Max Thinking sends
    reasoning_effort=max, and the reasoning budget is either the one the packet declares or
    the engine default (recorded as such, never invented here).
    """
    cid = case.get("case") or case.get("id")
    raw = case.get("max_tokens")
    if raw is None:
        raw = packet.get("max_tokens")
    if raw is None:
        raise ValueError(f"case {cid}: no max_tokens (case or packet)")
    mt = int(raw)
    if not 1 <= mt <= MAX_TEST_OUTPUT_TOKENS:
        raise ValueError(f"case {cid}: max_tokens must be in [1, {MAX_TEST_OUTPUT_TOKENS}], got {mt}")
    cap = (profile or {}).get("max_output")
    if cap and mt > int(cap):
        raise ValueError(f"case {cid}: max_tokens {mt} exceeds server max_output {cap}")
    effort = case.get("reasoning_effort") or packet.get("reasoning_effort") or "max"
    efforts = (profile or {}).get("efforts")
    if isinstance(efforts, list) and effort not in efforts:
        raise ValueError(f"case {cid}: server does not accept reasoning_effort={effort!r} (has {efforts})")
    budget = case.get("reasoning_budget_tokens")
    if budget is None:
        budget = packet.get("reasoning_budget_tokens")
    declared = budget is not None
    budget = (0 if effort == "off" else mt) if not declared else int(budget)
    if not 0 <= budget <= mt or (effort == "off" and budget) or (effort != "off" and not budget):
        raise ValueError(f"case {cid}: reasoning budget {budget} is incompatible with {effort=} and max_tokens {mt}")
    # Max Thinking gets the whole max_tokens, and the budget is always sent explicitly: a server
    # default shorter than the request (the 1100-vs-4096 case) can then never apply silently.
    wall = budget
    return {"max_tokens": mt, "reasoning_effort": effort, "reasoning_budget_tokens": budget,
            "wall": wall, "wall_source": "declared" if declared else "inferred(max_tokens)",
            "sampling": {**TRIAL_SAMPLING,
                         **sampling_overrides(packet.get("sampling", {})),
                         **sampling_overrides(case.get("sampling", {}))}}


def chat_headers(adapter_id):
    """The engine binds an adapter per request by this header -- the body has no such field.

    Sending the id in the body instead is the failure that reads as `adapter: off` on the
    candidate leg: the request looks right and runs unedited.
    """
    return {"X-Strata-Adapter": adapter_id} if adapter_id else {}


def chat_body(model, messages, params):
    body = {"model": model, "messages": messages, "max_tokens": params["max_tokens"],
            **params["sampling"],
            "stream": False, "reasoning_effort": params["reasoning_effort"]}
    if params.get("reasoning_budget_tokens"):
        body["reasoning_budget_tokens"] = params["reasoning_budget_tokens"]
    return body


def normalize_case(case, packet, index=0):
    """Accept both manifest cases (driver+graders) and bench cases (input.prompt+oracle)."""
    c = dict(case)
    cid = c.get("case") or c.get("id") or f"case-{index}"
    c["case"] = cid
    driver = c.get("driver")
    if not isinstance(driver, dict) or not driver.get("id"):
        payload = c.get("input") if isinstance(c.get("input"), dict) else {}
        if isinstance(payload.get("messages"), list) and payload["messages"]:
            c["driver"] = {"id": "chat"}
        elif isinstance(payload.get("prompt"), str) and payload["prompt"].strip():
            c["driver"] = {"id": "prompt"}
        else:
            raise ValueError(f"case {cid}: no driver and no input.prompt")
    elif c["driver"]["id"] not in SUPPORTED_DRIVERS:
        raise ValueError(f"case {cid}: unsupported driver {c['driver']['id']!r}")
    else:
        payload = c.get("input") if isinstance(c.get("input"), dict) else {}
        if c["driver"]["id"] == "prompt" and not isinstance(payload.get("prompt"), str) and c.get("prompt"):
            c["input"] = {"prompt": c["prompt"]}
        elif c["driver"]["id"] == "chat" and not payload.get("messages") and c.get("messages"):
            c["input"] = {"messages": c["messages"]}
    graders = c.get("graders")
    if not isinstance(graders, list) or not graders:
        oracle = c.get("oracle") or {}
        if isinstance(oracle.get("pattern"), str):
            c["graders"] = [{"id": "regex"}]
        elif oracle.get("answer") is not None:
            c["graders"] = [{"id": "exact_answer"}]
        else:
            raise ValueError(f"case {cid}: no graders and no usable oracle")
    for grader in c["graders"]:
        if grader.get("id") not in SUPPORTED_GRADERS:
            raise ValueError(f"case {cid}: unsupported grader {grader.get('id')!r}")
    if not isinstance(c.get("input"), dict):
        raise ValueError(f"case {cid}: no input")
    return c


def validate_packet(packet, profile=None):
    """Expanded manifest, found ids, effective tokens/effort, server compatibility."""
    problems, plan = [], []
    if not packet.get("server"):
        problems.append("packet has no server")
    if not packet.get("model"):
        problems.append("packet has no model")
    cases = packet.get("cases") or []
    if not cases:
        problems.append("packet has no cases")
    seen = set()
    for index, case in enumerate(cases):
        try:
            norm = normalize_case(case, packet, index)
        except ValueError as exc:
            problems.append(str(exc))
            continue
        if norm["case"] in seen:
            problems.append(f"duplicate case id {norm['case']!r}")
        seen.add(norm["case"])
        try:
            research.validate_grader(norm)
            params = effective_params(norm, packet, profile)
            inputs = norm.get("input") or {}
            if "environment" in inputs:
                if norm["driver"]["id"] != "pi_workspace":
                    raise ValueError("input.environment requires the pi_workspace driver")
                if any(g["id"] not in {"workspace_tests", "workspace_action"} for g in norm["graders"]):
                    raise ValueError("Container trials support only workspace_tests and workspace_action")
                from trial_environment import preflight
                preflight(inputs["environment"], (norm.get("oracle") or {}).get("command"))
        except (ValueError, OSError) as exc:
            problems.append(f"case {norm['case']}: {exc}")
            continue
        plan.append({"case": norm["case"], "max_tokens": params["max_tokens"],
                     "reasoning_effort": params["reasoning_effort"],
                     "reasoning_budget_tokens": params["reasoning_budget_tokens"],
                     "wall": params["wall"], "wall_source": params["wall_source"],
                     "sampling": params["sampling"],
                     "driver": norm["driver"]["id"], "graders": [g["id"] for g in norm["graders"]],
                     "regression": bool(norm.get("regression")), "held_out": bool(norm.get("held_out"))})
    adapter_id = packet.get("adapter")
    profile = profile or {}
    compat = {"ok": True, "notes": ["no adapter"]}
    if adapter_id and not (ROOT / "adapters" / (adapter_id + ".json")).is_file():
        problems.append(f"adapter artifact missing: adapters/{adapter_id}.json")
    elif adapter_id:
        compat = adapter_compat(adapter_id, profile)
        problems.extend(compat["notes"]) if not compat["ok"] else None
    parent = packet.get("parent")
    if parent:
        if not re.fullmatch(r"[a-f0-9]{24}", parent) or not (ROOT / "adapters" / (parent + ".json")).is_file():
            problems.append(f"parent artifact missing or invalid: {parent!r}")
        else:
            parent_compat = adapter_compat(parent, profile)
            if not parent_compat["ok"]:
                problems.extend("parent: " + note for note in parent_compat["notes"])
        if parent == adapter_id:
            problems.append("parent and candidate must be distinct")
    want = packet.get("profile") or {}
    if isinstance(want, dict) and want:
        for key, label in (("engine_layer", "layer"), ("engine_width", "width"), ("engine_selfedit", "self-edit")):
            if want.get(key) is not None and profile.get(key) is not None and int(want[key]) != int(profile[key]):
                problems.append(f"packet asks for engine {label} {want[key]}, server is {profile[key]}")
    return {"ok": not problems, "problems": problems, "plan": plan,
            "adapter": adapter_id, "adapter_sha": compat.get("artifact_sha")
            or (_sha256_file(ROOT / "adapters" / (adapter_id + ".json")) if adapter_id else None),
            "adapter_compat": compat, "engine": {"selfedit": profile.get("selfedit"),
                                                 "layer": profile.get("engine_layer"),
                                                 "width": profile.get("engine_width")}}


def case_key(case, model, server, params=None, identity=None, adapter=None):
    """Cache identity: model, build, adapter, input, params. Nothing looser is reusable."""
    # `oracle` joins the key. It was absent, and trial 46d2f418e464cef2df59a898 paid for that: four of
    # its five cases came back cached:true -- base_reused 4 -- even though de_app had just been applied
    # to their test code, so a re-measurement intended to retire stale verdicts retired none of them.
    # The superseding def of this function below omits it while the older one above includes it; the
    # newer shape won and quietly dropped a hashed field.
    payload = {"driver": case.get("driver"), "input": case.get("input"),
               "oracle": case.get("oracle"),
               "max_tokens": (params or {}).get("max_tokens", case.get("max_tokens")),
               "effort": (params or {}).get("reasoning_effort"),
               "budget": (params or {}).get("reasoning_budget_tokens"),
               "model": model, "server": server, "sampling": (params or {}).get("sampling", TRIAL_SAMPLING),
               "identity": identity, "adapter": adapter,
               # Optional repeat marker so one verbatim case can be read several times for noise. It only splits
               # cache entries; prompt, oracle and grading stay untouched, and cases without it keep old keys.
               "measurement_tag": case.get("measurement_tag")}
    if (case.get("driver") or {}).get("id") in ("pi_prompt","pi_workspace"):
        here = Path(__file__).resolve().parent
        payload["pi_driver"] = [_sha256_file(here / name) for name in (
            "pi_trial_driver.py", "pi-trials/extensions/trial-params.ts",
            "pi-trials/extensions/trial-workspace.ts")]
    if (case.get("driver") or {}).get("id")=="workspace":
        payload["workspace_driver"]=_sha256_file(Path(__file__).with_name("workspace_driver.py"))
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode()).hexdigest()


def cache_get(key, identity=None, params=None, case=None):
    path = BASE_CACHE / (key + ".json")
    if not path.is_file():
        return None
    try:
        entry = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return None
    if identity is not None and entry.get("identity") != identity:
        return None
    if params is not None and entry.get("params") != params:
        return None
    result = entry.get("answer")
    if not isinstance(result, dict) or result.get("error"):
        return None
    driver = ((case or {}).get("driver") or {}).get("id")
    if driver in {"workspace", "pi_workspace"} and not isinstance(result.get("files"), dict):
        return None
    if driver in {"pi_prompt", "pi_workspace"} and not result.get("pi_session"):
        return None
    result = dict(result)
    result.setdefault("params", entry.get("params"))
    result["cached"] = True
    return result


def cache_put(key, identity, params, answer, source):
    BASE_CACHE.mkdir(parents=True, exist_ok=True)
    stored = {k: answer.get(k) for k in ("content", "reasoning", "finish", "usage", "elapsed_s",
                                         "think_tokens", "budget_wall", "contract_budget_exhausted", "wall_source", "files",
                                         "final", "steps", "events", "trajectory",
                                         "pi_session", "pi_session_id", "pi_events")}
    write_json(BASE_CACHE / (key + ".json"),
               {"identity": identity, "params": params, "sampling": params["sampling"], "case_key": key,
                "source": source, "created_at": time.time(), "answer": stored})


def _echo_ok(echo, adapter_id):
    if adapter_id is None:
        return echo in (None, "", "-")
    return echo == adapter_id


def wall_detail(truncated: bool, counted_wall: bool) -> str:
    """Which limit actually ended the leg. Pure, so tools/test-wall-detail.py can pin all four answers.

    Extracted rather than inlined because run_leg performs an HTTP request and cannot be exercised
    without a live engine; the derivation itself needs no server, so giving it a name is what makes it
    testable instead of merely reviewed.
    """
    if truncated and counted_wall:
        return "per_request_and_aggregate"
    if truncated:
        return "per_request_output_allowance"
    if counted_wall:
        return "aggregate_reasoning_budget"
    return "none"


def run_leg(server, model, case, params, adapter_id=None):
    """One generation plus the engine's own confirmation of the identity it ran under.

    The `X-Strata-Adapter` echo only repeats what the client asked, so the proof is read from
    /v1/adapter-leases `last_request` after every generation -- including every workspace step.
    A leg without that confirmation is never valid (`adapter_ok` False -> invalid pair).
    """
    expected = adapter_id or "off"
    del HTTP_LOG[:]
    started = time.time()
    proofs = []
    verify_s = 0.0

    def verify():
        """Ask the engine which identity the request it just finished ran under."""
        nonlocal verify_s
        t0 = time.time()
        st = lease_state(server)
        verify_s += time.time() - t0
        seen = ((st or {}).get("applied", (st or {}).get("last_request")) or {}).get("adapter")
        proofs.append(seen)
        if not st:
            return None                      # the server does not record identities: echo fallback
        return seen == expected

    def trial_http(server, path, body):
        return http(server, path, body, headers={"X-Strata-SelfEdit-Trial": "1"})

    if case["driver"]["id"] in {"pi_prompt", "pi_workspace"}:
        from pi_trial_driver import run_pi_prompt
        result = run_pi_prompt(server, model, case, params, verify, expected)
    elif case["driver"]["id"] == "workspace":
        from workspace_driver import run_workspace
        result = run_workspace(server, model, case, budget_tokens=params["max_tokens"],
                               step_tokens=int((case.get("input") or {}).get("step_tokens") or 320),
                               http=trial_http, verify=verify,
                               reasoning_effort=params["reasoning_effort"],
                               reasoning_budget_tokens=params["reasoning_budget_tokens"],
                               sampling=params["sampling"])
        result["elapsed_s"] = round(time.time() - started, 3)
    else:
        status, payload = trial_http(server, "/v1/chat/completions", chat_body(model, messages_for(case), params))
        served = verify()
        elapsed = round(time.time() - started, 3)
        if status != 200:
            result = {"error": f"HTTP {status}: {payload.get('error', payload)}", "elapsed_s": elapsed}
        else:
            choice = (payload.get("choices") or [{}])[0]
            message = choice.get("message") or {}
            result = {"content": message.get("content") or "",
                      "reasoning": message.get("reasoning_content") or "",
                      "finish": choice.get("finish_reason"), "usage": payload.get("usage") or {},
                      "elapsed_s": elapsed}
        if served is None:
            proofs.clear()
    echoes = [entry["applied"] for entry in HTTP_LOG if entry["path"].startswith("/v1/chat")]
    usage = result.get("usage") or {}
    think = int(usage.get("reasoning_tokens") or 0)
    engine_proofs = [p for p in proofs if p is not None]
    if proofs and all(p is not None for p in proofs):
        adapter_ok = bool(engine_proofs) and all(p == expected for p in engine_proofs)
        result["proof_source"] = "engine"
    else:
        adapter_ok = False
        result["proof_source"] = "unconfirmed"
    result["params"] = params
    result["adapter_echo"] = echoes
    result["adapter_proof"] = proofs
    result["adapter_ok"] = bool(adapter_ok)
    result["think_tokens"] = think
    result["verify_s"] = round(verify_s, 3)
    truncated = str(result.get("finish") or "").lower() == "length"
    counted_wall = bool(think and think >= max(8, int(params["wall"]) - 4))
    # A leg cut off by the server never answers the question that was asked; when the count is far
    # below the requested wall the engine silently served a shorter budget (the 1100-vs-4096 case).
    result["truncated"] = truncated
    result["budget_wall"] = bool(counted_wall or truncated)
    completion = int(usage.get("completion_tokens") or 0)
    result["contract_budget_exhausted"] = bool(
        truncated and (completion >= params["max_tokens"] or (params["wall"] > 0 and think >= params["wall"])))
    result["wall_source"] = (params["wall_source"] if counted_wall
                             else ("finish_reason=length" if truncated else params["wall_source"]))
    # Name the limit that fired. wall_source only reports whether the aggregate was inferred, while
    # finish='length' arrives per REQUEST -- generate.cpp's DONE line carries stop|length|cancel|nonfinite
    # for ONE generation -- so a reader could not tell a per-request cut from an exhausted packet budget.
    # Two of five frontier cases ended on it having written no deliverable, which is why this exists.
    result["wall_detail"] = wall_detail(truncated, counted_wall)
    if result.get("tool_budget_exhausted"):
        result.update(wall_detail="workspace_action_limit", wall_source="max_steps",
                      budget_wall=True, contract_budget_exhausted=False)
    result["elapsed_s"] = result.get("elapsed_s") or round(time.time() - started, 3)
    return result


def leg_artifact(work_dir, case_id, leg):
    if leg not in {"base", "candidate", "escalated", "confirm_base", "confirm_candidate"}:
        raise ValueError(f"Unknown leg: {leg!r}")
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", case_id)
    return Path(work_dir) / f"{slug}.{leg}.json"


def grade_leg(case, leg):
    """Grading reads the stored answer; regenerating is never needed to change a parser."""
    if leg.get("error"):
        return {"verdict": "error", "graders": [], "reason": str(leg["error"])}
    if leg.get("contract_budget_exhausted"):
        return {"verdict": "fail", "graders": [], "reason": "exhausted the declared generation budget"}
    from trial_environment import EnvironmentFailure
    try:
        verdicts = grade(case, leg.get("content") or "", leg)
    except EnvironmentFailure as exc:
        return {"verdict": "error", "graders": [], "reason": str(exc)}
    return {"verdict": "pass" if case_ok(verdicts) else "fail", "graders": verdicts, "reason": "",
            "graded_files": graded_root_listing(leg)}


def pair_verdict(case, base, cand, packet):
    """invalid > budget_wall > error > graded comparison. Adapter proof gates every pair."""
    ungraded = {"verdict": "ungraded", "graders": []}
    if not base.get("adapter_ok"):
        return "invalid", "parent identity not confirmed: %r" % (base.get("adapter_proof"),), ungraded, ungraded
    if not cand.get("adapter_ok"):
        seen = sorted({str(e) for e in (cand.get("adapter_echo") or []) if e})
        return "invalid", "adapter not confirmed on the candidate leg: echo=%s" % (seen or "none"), ungraded, ungraded
    def unverified_wall(leg):
        return leg.get("budget_wall") and not leg.get("contract_budget_exhausted")

    if unverified_wall(base) or unverified_wall(cand):
        who = "candidate" if unverified_wall(cand) else "base"
        leg = cand if cand.get("budget_wall") else base
        return ("budget_wall",
                f"{who} spent {leg.get('think_tokens')} reasoning tokens (wall {leg['params']['wall']}, "
                f"{leg.get('wall_source')})", ungraded, ungraded)
    if base.get("error") or cand.get("error"):
        return "error", base.get("error") or cand.get("error"), ungraded, ungraded
    bg = grade_leg(case, base)
    cg = grade_leg(case, cand)
    if bg["verdict"] == "error" or cg["verdict"] == "error":
        return "error", bg["reason"] or cg["reason"], bg, cg
    b, c = bg["verdict"] == "pass", cg["verdict"] == "pass"
    gain = 0 if case.get("regression") else int(packet.get("cost_gain_tokens") or 0)
    bt = (base.get("usage") or {}).get("completion_tokens")
    ct = (cand.get("usage") or {}).get("completion_tokens")
    if c and not b:
        return "win", "candidate passed, base failed", bg, cg
    if b and not c:
        return "loss", "base passed, candidate failed", bg, cg
    if b and c:
        if gain and isinstance(bt, int) and isinstance(ct, int) and bt - ct >= gain:
            return "win", f"both correct, {bt} -> {ct} completion tokens", bg, cg
        if gain and isinstance(bt, int) and isinstance(ct, int) and ct - bt >= gain:
            return "loss", f"both correct but {bt} -> {ct} completion tokens", bg, cg
        return "tie", "both passed", bg, cg
    return "both_failed", "neither passed", bg, cg


def early_stop(counters, packet, remaining):
    """Promotion-side verdict: stop the moment the accepted criterion is out of reach."""
    criterion = packet.get("criterion") or {}
    promotion = str(criterion.get("promotion") or "capability")
    if promotion == "baseline":
        return None
    if counters["invalid"]:
        return "invalid pair: the adapter was not confirmed on every leg"
    if counters["loss"]:
        return f"sensitive regression: {counters['loss']} loss(es)"
    if counters["budget_wall"]:
        return "thinking budget wall: the pair cannot be judged at these params"
    if counters["error"]:
        return f"generation error: {counters['error']} pair(s)"
    # A both-failed case is not an immediate stop: it only removes one possible win, and the
    # arithmetic below already counts it. Stopping on the first one abandons a packet that
    # could still reach its criterion on the remaining cases.
    need = int(criterion.get("wins") or 2)
    if counters["win"] + remaining < need:
        return f"criterion unreachable: {counters['win']} win(s), {remaining} case(s) left, need {need}"


def paired_results_by_family(pairs):
    families = {}
    for pair in pairs:
        family = pair["family"] or pair["group"] or "unclassified"
        counts = families.setdefault(family, {"pairs": 0, "repairs": 0, "regressions": 0,
                                             "both_pass": 0, "both_fail": 0, "ungraded": 0,
                                             "tokens_saved_on_joint_pass": 0,
                                             "tokens_saved_total_on_joint_pass": 0})
        counts["pairs"] += 1
        if pair["verdict"] in {"invalid", "budget_wall", "error"}:
            counts["ungraded"] += 1
            continue
        before, after = case_ok(pair["base_graders"]), case_ok(pair["candidate_graders"])
        key = ({(False, True): "repairs", (True, False): "regressions",
                (True, True): "both_pass", (False, False): "both_fail"})[before, after]
        counts[key] += 1
        base_tokens, candidate_tokens = ((pair[leg].get("usage") or {}).get("completion_tokens")
                                         for leg in ("base", "candidate"))
        if key == "both_pass" and isinstance(base_tokens, int) and isinstance(candidate_tokens, int):
            counts["tokens_saved_on_joint_pass"] += base_tokens - candidate_tokens
        # Completion is not where an agent episode spends its tokens.  Trial
        # c122e7a5baca7ec77acffcdf read +1176 on completion while the candidate used 26430 total
        # against the base's 62058 -- 2.35x fewer -- and 15060 prompt against 49512, 3.29x fewer.
        # The prompt side is the cost of re-reading accumulated context every turn, so saving steps
        # saves far more there than in the answer itself.  Record both; change neither, because the
        # promotion criterion has been read against the completion figure all session.
        base_total, candidate_total = ((pair[leg].get("usage") or {}).get("total_tokens")
                                       for leg in ("base", "candidate"))
        if key == "both_pass" and isinstance(base_total, int) and isinstance(candidate_total, int):
            counts["tokens_saved_total_on_joint_pass"] += base_total - candidate_total
    return families


def lease_state(server):
    """The engine's own record of the identity each finished request ran under."""
    try:
        status, payload = http(server, "/v1/adapter-leases", timeout=15)
    except (URLError, OSError):
        return None
    return payload if status == 200 else None


def free_ram_gb():
    """Free physical RAM in GB, or None when psutil is unavailable."""
    try:
        import psutil
    except ImportError:
        return None
    try:
        return round(psutil.virtual_memory().available / (1024 ** 3), 1)
    except Exception:
        return None


def run_bound_leg(server, model, case, params, adapter_id, summary):
    """Keep the request identity scoped to one leg, including escalated repeats."""
    if not adapter_id:
        return run_leg(server, model, case, params)
    artifact = load_json(ROOT / "adapters" / (adapter_id + ".json"))
    started = time.monotonic()
    status, payload = http(server, "/v1/adapter-leases",
                           {"ttl_seconds": 10, "stack": [{"id": adapter_id, "artifact": artifact}]})
    summary["lease_overhead_s"] += time.monotonic() - started
    token = payload.get("lease_token") if status == 200 else None
    if not token:
        return {"error": f"lease failed: HTTP {status} {payload.get('error', '')}",
                "adapter_ok": False, "params": params}
    keeper = LeaseKeeper(server, token)
    keeper.start()
    try:
        result = run_leg(server, model, case, params, adapter_id)
    finally:
        keeper.stop()
        started = time.monotonic()
        request = Request(server.rstrip("/") + "/v1/adapter-leases",
                          headers={"Authorization": "Bearer " + token}, method="DELETE")
        try:
            with build_opener(ProxyHandler({})).open(request, timeout=10):
                release_error = None
        except (HTTPError, URLError, OSError) as exc:
            release_error = f"could not confirm lease release: {exc}"
        summary["lease_overhead_s"] += time.monotonic() - started
    if keeper.error or release_error:
        result.update(error=release_error or f"lease renewal failed: {keeper.error}", adapter_ok=False)
    return result


def evaluate(packet, work_dir=None, state=None, save=None, on_pair=None):
    """The single executor. Validates, generates, verdicts per pair, stops early, exports.

    Two phases, because a base leg must never run under a candidate lease: every base answer is
    generated (or reused) while no lease is held, then the candidate legs run under one lease.
    Every generation is checked against the engine's `last_request` record on /v1/adapter-leases,
    so a leg whose adapter was not actually applied yields an invalid pair instead of a verdict.
    """
    started = time.time()
    server, model = packet["server"], packet["model"]
    adapter_id = packet.get("adapter")
    mode = str(packet.get("mode") or ("promotion" if adapter_id else "baseline"))
    identity = build_identity(server, model)
    profile = server_profile(server)
    validation = validate_packet(packet, profile)
    state = state if state is not None else {}
    state.setdefault("cases", [])
    save = save or (lambda: None)

    summary = {"research_protocol": research.PROTOCOL, "contract": CONTRACT_VERSION, "mode": mode, "adapter": adapter_id,
               "identity": identity, "validation": validation, "pairs": 0, "wins": 0, "losses": 0,
               "ties": 0, "both_failed": 0, "invalid": 0, "budget_wall": 0, "error": 0,
               "unknown": 0, "tokens_spent": 0,
               "token_budget": int((packet.get("budget") or {}).get("max_total_tokens") or 0),
               "base_generated": 0, "base_reused": 0, "base_regenerated": 0, "candidate_legs": 0,
               "first_verdict_s": None, "first_valid_verdict_s": None,
               "lease_overhead_s": 0.0, "proof_source": None,
               "stop_reason": None, "partial": False, "passed": False, "status": "failed"}
    if not validation["ok"]:
        summary.update({"stop_reason": "invalid packet: " + "; ".join(validation["problems"]),
                        "partial": True, "status": "invalid"})
        if work_dir is not None:
            write_json(Path(work_dir) / "result.json", {"summary": summary, "pairs": [],
                                                        "contract": CONTRACT_VERSION})
        return {"summary": summary, "pairs": [], "stop_reason": summary["stop_reason"],
                "identity": identity, "validation": validation}

    cases = [normalize_case(case, packet, i) for i, case in enumerate(packet.get("cases") or [])]
    if mode == "promotion" and packet.get("regressions_first", True):
        cases.sort(key=lambda c: (not c.get("regression"), bool(c.get("held_out"))))

    counters = {"win": 0, "loss": 0, "tie": 0, "both_failed": 0, "invalid": 0,
                "budget_wall": 0, "error": 0, "unknown": 0}
    pairing = []
    stop_reason = None
    max_total = summary["token_budget"]
    max_seconds = float(packet.get("max_seconds") or 0)
    ram_floor_gb = float(packet.get("ram_floor_gb") or 0)
    started = time.time()
    spent = 0
    seen_bases = set()
    bases = {}
    parent = packet.get("parent")
    summary["parent"] = parent

    def cancelled():
        return work_dir is not None and (Path(work_dir) / "cancel.requested").exists()

    for current_case in cases:
        if cancelled():
            stop_reason = "cancelled at pair boundary"
        if stop_reason:
            break
        batch = [current_case]
        # ---- phase 1: base legs, never under a lease --------------------------------------
        for case in batch:
            if max_seconds and time.time() - started > max_seconds:
                stop_reason = f"time budget: {round(time.time() - started, 1)}s > {max_seconds}s"
                break
            free_gb = free_ram_gb()
            if ram_floor_gb and free_gb is not None and free_gb < ram_floor_gb:
                stop_reason = f"low RAM: {free_gb}GB < {ram_floor_gb}GB"
                break
            # Repeats and sham arms need independent generation even if the request
            # is byte-identical to an earlier arm. Keep ordinary baseline caching.
            if case.get("diagnostic_role"):
                case = dict(case, fresh_replay=True)
            name = case["case"]
            params = effective_params(case, packet, profile)
            key = case_key(case, model, server, params, identity, parent)
            base = None if case.get("fresh_replay") else cache_get(key, identity, params, case)
            if base is not None:
                # proven adapter-free when generated: the key pins identity, params and adapter=None
                base.update(adapter_ok=True, adapter_echo=["cached"], adapter_proof=[f"cached:{parent or 'off'}"],
                            budget_wall=bool(base.get("budget_wall")))
                summary["base_reused"] += 1
                state["cases"].append({"case": name, "phase": "base", "cached": True})
            else:
                state.update(stage="baseline", active_case=name)
                save()
                base = run_bound_leg(server, model, case, params, parent, summary)
                summary["base_generated"] += 1
                if key in seen_bases:
                    summary["base_regenerated"] += 1
                seen_bases.add(key)
                if not case.get("fresh_replay") and not base.get("error") and base.get("adapter_ok"):
                    cache_put(key, identity, params, base, packet.get("source") or "evaluate")
                state["cases"].append({"case": name, "phase": "base", "cached": False,
                                       "adapter_proof": base.get("adapter_proof")})
            summary["proof_source"] = summary["proof_source"] or base.get("proof_source")
            if not base.get("cached"):
                spent += int((base.get("usage") or {}).get("total_tokens") or 0)
            bases[name] = (base, params)
            if work_dir is not None:
                write_json(leg_artifact(work_dir, name, "base"), base)
            if mode == "baseline" or adapter_id is None:
                if not base.get("adapter_ok") or (base.get("budget_wall") and not base.get("contract_budget_exhausted")):
                    summary["invalid"] += 1
                    graded = {"verdict": "invalid", "reason": base.get("error") or
                              "parent identity or effective budget not confirmed", "graders": []}
                else:
                    graded = grade_leg(case, base)
                if graded["verdict"] == "error":
                    summary["error"] += 1
                pairing.append({"case": name, "verdict": graded["verdict"], "reason": graded["reason"],
                                "graders": graded["graders"],
                                # Persisted here rather than only returned: the first version put
                                # graded_files on grade_leg's return value alone, and trial
                                # 348772571c874ebeeec2b7a5 shows why that is not enough -- 'graded_files'
                                # appears NOWHERE in its result.json and pairs is empty, because the
                                # pairing entry is what gets written and it never carried the field.
                                "graded_files": graded.get("graded_files"),
                                "held_out": bool(case.get("held_out")),
                                "params": params, "adapter_proof": base.get("adapter_proof"),
                                "base": {"content": base.get("content"), "error": base.get("error"), "pi_session": base.get("pi_session"),
                                         "usage": base.get("usage"), "cached": bool(base.get("cached"))}})
                summary["pairs"] += 1
                state["cases"].append({"case": name, "phase": "base-graded", "verdict": graded["verdict"],
                                       "usage": base.get("usage"), "elapsed_s": base.get("elapsed_s")})
                save()
                if packet.get("local_replay"):
                    expected="pass" if case.get("regression") else "fail"
                    if base.get("budget_wall") or base.get("contract_budget_exhausted") or graded["verdict"] != expected:
                        stop_reason = ("Local baseline inconclusive: " + name +
                                       (" hit a limit" if base.get("budget_wall") else " expected " + expected +
                                        ", got " + graded["verdict"]) + ". Inspect saved leg before repeating.")
                        break
            if max_total and spent >= max_total:
                stop_reason = f"token budget exhausted: {spent}/{max_total}"
                break
        save()

        for case in batch:
            if cancelled():
                stop_reason = "cancelled before candidate"
            if stop_reason or not adapter_id:
                break
            if max_seconds and time.time() - started > max_seconds:
                stop_reason = f"time budget: {round(time.time() - started, 1)}s > {max_seconds}s"
                break
            free_gb = free_ram_gb()
            if ram_floor_gb and free_gb is not None and free_gb < ram_floor_gb:
                stop_reason = f"low RAM: {free_gb}GB < {ram_floor_gb}GB"
                break
            name = case["case"]
            if name not in bases:
                stop_reason = stop_reason or f"no base leg for {name} (base phase stopped early)"
                break
            base, params = bases[name]
            remaining_after = len(cases) - len(pairing) - 1
            state.update(stage="candidate", active_case=name)
            save()
            cand = run_bound_leg(server, model, case, params, adapter_id, summary)
            summary["candidate_legs"] = summary.get("candidate_legs", 0) + 1
            spent += int((cand.get("usage") or {}).get("total_tokens") or 0)
            if work_dir is not None:
                write_json(leg_artifact(work_dir, name, "candidate"), cand)

            verdict, reason, bg, cg = pair_verdict(case, base, cand, packet)
            if verdict == "budget_wall" and packet.get("escalate_max_tokens"):
                raised = int(packet["escalate_max_tokens"])
                if raised > params["max_tokens"]:
                    params2 = effective_params(dict(case, max_tokens=raised), packet, profile)
                    key2 = case_key(case, model, server, params2, identity, parent)
                    base2 = None if case.get("fresh_replay") else cache_get(key2, identity, params2, case)
                    if base2 is None:
                        base2 = run_bound_leg(server, model, case, params2, parent, summary)
                        summary["base_generated"] += 1
                        summary["base_regenerated"] += 1
                        if not case.get("fresh_replay") and not base2.get("error") and base2.get("adapter_ok"):
                            cache_put(key2, identity, params2, base2, "escalation")
                        spent += int((base2.get("usage") or {}).get("total_tokens") or 0)
                    else:
                        base2.update(adapter_ok=True, adapter_echo=["cached"],
                                     adapter_proof=[f"cached:{parent or 'off'}"])
                        summary["base_reused"] += 1
                    cand2 = run_bound_leg(server, model, case, params2, adapter_id, summary)
                    summary["candidate_legs"] += 1
                    spent += int((cand2.get("usage") or {}).get("total_tokens") or 0)
                    verdict, reason, bg, cg = pair_verdict(case, base2, cand2, packet)
                    reason = f"escalated {params['max_tokens']}->{raised}: " + reason
                    base, cand, params = base2, cand2, params2
                    if work_dir is not None:
                        write_json(leg_artifact(work_dir, name, "escalated"),
                                   {"base": base, "candidate": cand, "params": params})

            confirmation = None
            pi_pair = case["driver"]["id"].startswith("pi_")
            if packet.get("verify_wins") and pi_pair and verdict in ("win","tie","loss","both_failed"):
                if not base.get("input_sha256") or base["input_sha256"] != cand.get("input_sha256"):
                    verdict, reason = "invalid", "Pi initial input fingerprints missing or different"
            if verdict == "win" and packet.get("verify_wins"):
                confirmation = {"order": "ABBA", "confirmed": False, "first_reason": reason}
                repeats = {}
                for side, aid in (("candidate", adapter_id), ("base", parent)):
                    if (cancelled() or (max_total and spent >= max_total)
                            or (max_seconds and time.time() - started >= max_seconds)
                            or (ram_floor_gb and (free_ram_gb() or 0) < ram_floor_gb)):
                        confirmation["blocked"] = "cancelled or resource limit"
                        break
                    state.update(stage="confirm_" + side, active_case=name)
                    save()
                    leg = run_bound_leg(server, model, case, params, aid, summary)
                    repeats[side] = leg
                    summary["candidate_legs" if side == "candidate" else "base_generated"] += 1
                    spent += int((leg.get("usage") or {}).get("total_tokens") or 0)
                    if work_dir is not None:
                        write_json(leg_artifact(work_dir, name, "confirm_" + side), leg)
                if len(repeats) == 2:
                    rb, rc = repeats["base"], repeats["candidate"]
                    rv, rr, rg, cg2 = pair_verdict(case, rb, rc, packet)
                    legs = [base, cand, rc, rb]
                    sessions = [l.get("pi_session") for l in legs]
                    independent = (not case["driver"]["id"].startswith("pi_")
                                   or (all(sessions) and len(set(sessions)) == 4))
                    if pi_pair:
                        independent = independent and all(l.get("input_sha256")==base["input_sha256"] for l in legs)
                    clean = independent and not any(l.get("cached") or l.get("contract_budget_exhausted")
                                                    or l.get("budget_wall") for l in legs)
                    confirmation["excluded_legs"] = {
                        name: [flag for flag in ("cached", "contract_budget_exhausted", "budget_wall") if leg.get(flag)]
                        for name,leg in zip(("base","candidate","confirm_candidate","confirm_base"),legs)
                        if any(leg.get(flag) for flag in ("cached","contract_budget_exhausted","budget_wall"))
                    }
                    confirmation["total_budget_exceeded"] = bool(max_total and spent > max_total)
                    same = (bg["verdict"], cg["verdict"]) == (rg["verdict"], cg2["verdict"])
                    confirmation.update(reverse=rv, reason=rr, independent=independent,
                                        grades=[bg["verdict"],cg["verdict"],cg2["verdict"],rg["verdict"]],
                                        sessions=sessions, confirmed=bool(clean and same and rv=="win"
                                        and not (max_total and spent > max_total)))
                if not confirmation["confirmed"]:
                    verdict = "loss" if confirmation.get("reverse") == "loss" else "invalid"
                    reason = "Unconfirmed initial win: " + str(confirmation)
                    summary["unconfirmed_wins"] = summary.get("unconfirmed_wins", 0) + 1

            if verdict in counters:
                counters[verdict] += 1
            else:
                counters["unknown"] += 1
            summary["pairs"] += 1
            now = round(time.time() - started, 3)
            if summary["first_verdict_s"] is None:
                summary["first_verdict_s"] = now
            if verdict in ("win", "tie", "loss") and summary["first_valid_verdict_s"] is None:
                summary["first_valid_verdict_s"] = now
            pair = {"case": name, "verdict": verdict, "reason": reason, "params": params,
                    "family": case.get("family"), "group": case.get("group"),
                    "held_out": bool(case.get("held_out")), "regression": bool(case.get("regression")),
                    "adapter_proof": {"base": base.get("adapter_proof"),
                                      "candidate": cand.get("adapter_proof")},
                    "base": {"content": base.get("content"), "error": base.get("error"), "pi_session": base.get("pi_session"),
                             "usage": base.get("usage"), "think": base.get("think_tokens"),
                                 "budget_wall": base.get("budget_wall"),
                                 "contract_budget_exhausted": base.get("contract_budget_exhausted"),
                                 "cached": bool(base.get("cached"))},
                    "candidate": {"content": cand.get("content"), "error": cand.get("error"), "pi_session": cand.get("pi_session"),
                                  "usage": cand.get("usage"), "think": cand.get("think_tokens"),
                                      "budget_wall": cand.get("budget_wall"),
                                      "contract_budget_exhausted": cand.get("contract_budget_exhausted")},
                    "base_graders": bg["graders"], "candidate_graders": cg["graders"]}
            if pi_pair:
                pair["initial_inputs"] = [base.get("input_sha256"),cand.get("input_sha256")]
            if confirmation is not None:
                pair["confirmation"] = confirmation
            pairing.append(pair)
            state["cases"].append({"case": name, "phase": "verdict", "verdict": verdict, "reason": reason,
                                   "adapter_proof": pair["adapter_proof"]})
            save()
            if on_pair is not None:
                on_pair(pair)
            if work_dir is not None:
                write_json(Path(work_dir) / "pairs.partial.json",
                           {"pairs": pairing, "summary": summary, "stop_reason": stop_reason,
                            "identity": identity, "contract": CONTRACT_VERSION})
            if max_total and spent >= max_total and remaining_after:
                stop_reason = f"token budget exhausted: {spent}/{max_total}"
            if packet.get("local_replay") and (verdict != ("tie" if case.get("regression") else "win")
                    or (not case.get("regression") and (reason != "candidate passed, base failed" or base.get("contract_budget_exhausted")))):
                stop_reason = "Local criterion unreachable. Inspect this pair before any further repeats."
            if packet.get("diagnostic") and verdict in ("loss","invalid","error","budget_wall"):
                stop_reason = "Diagnostic stopped at " + verdict + ": inspect the transition and change mechanism"
            if mode == "promotion" and not stop_reason and not packet.get("diagnostic"):
                stop_reason = early_stop(counters, packet, remaining_after)

    comparable = counters["win"] + counters["loss"] + counters["tie"]
    criterion = packet.get("criterion") or {}
    promotion = str(criterion.get("promotion") or "capability")
    held_out = [p for p in pairing if p.get("held_out")]
    passed = False
    if promotion != "baseline" and not stop_reason and adapter_id:
        need = int(criterion.get("wins") or 2)
        passed = (counters["win"] >= need and not counters["loss"] and not counters["invalid"]
                  and not counters["budget_wall"] and not counters["error"] and not counters["both_failed"]
                  and counters["win"] + counters["tie"] == len(cases)
                  and (not criterion.get("require_held_out") or any(p["verdict"] == "win" for p in held_out)))
    baseline_invalid = summary["invalid"]
    baseline_error = summary["error"]
    summary.update({"wins": counters["win"], "losses": counters["loss"], "ties": counters["tie"],
                    "families": paired_results_by_family(pairing) if adapter_id and mode != "baseline" else {},
                    "invalid": counters["invalid"] + baseline_invalid, "budget_wall": counters["budget_wall"],
                    "both_failed": counters["both_failed"], "error": counters["error"] + baseline_error,
                    "unknown": counters["unknown"], "comparable": comparable,
                    "tokens_spent": spent, "stop_reason": stop_reason,
                    "adapter_mismatch": bool(counters["invalid"]),
                    "partial": bool(stop_reason) and not passed, "passed": passed,
                    "promotion": promotion, "elapsed_s": round(time.time() - started, 3),
                    "status": "passed" if passed else ("partial" if stop_reason else "failed")})
    if work_dir is not None:
        write_json(Path(work_dir) / "result.json",
                   {"summary": summary, "pairs": pairing, "stop_reason": stop_reason,
                    "identity": identity, "params": {"max_tokens": packet.get("max_tokens"),
                                                     "reasoning_effort": packet.get("reasoning_effort")},
                    "validation": validation, "contract": CONTRACT_VERSION})
    return {"summary": summary, "pairs": pairing, "stop_reason": stop_reason,
            "identity": identity, "validation": validation,
            "baseline": pairing if mode == "baseline" else None}


@contextmanager
def serial_trial(work):
    """Reserve the one-engine trial lane. Closing the process releases the OS lock."""
    with (work.parent / "runner.lock").open("a+b") as lock:
        while not (work / "cancel.requested").exists():
            lock.seek(0)
            if os.name == "nt":
                import msvcrt
                try:
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                except OSError as exc:
                    if exc.errno not in (13, 36):
                        raise
                    time.sleep(0.1)
                    continue
            else:
                import fcntl
                try:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    time.sleep(0.1)
                    continue
            yield True
            return
        yield False


def packet_from_manifest(submission, cases, bundle, server, model, max_total, default_max_tokens):
    return {"verify_wins": True, "id": submission.get("trial_id") or submission.get("id"),
            "server": server, "model": model, "adapter": submission.get("adapter_id"),
            "parent": submission.get("target_parent"),
            "cases": cases, "max_tokens": default_max_tokens,
            "reasoning_effort": bundle.get("reasoning_effort") or "max",
            "reasoning_budget_tokens": bundle.get("reasoning_budget_tokens"),
            "sampling": bundle.get("sampling", {}),
            "escalate_max_tokens": bundle.get("escalate_max_tokens"),
            "cost_gain_tokens": int(bundle.get("cost_gain_tokens") or 0),
            "mode": bundle.get("mode") or ("promotion" if submission.get("adapter_id") else "baseline"),
            "diagnostic": bundle.get("promotion") == "diagnostic",
            "local_replay": bool((bundle.get("experiment") or {}).get("local_replay")) and bundle.get("promotion")=="diagnostic",
            "criterion": {"promotion": bundle.get("promotion") or "capability",
                          "wins": int(bundle.get("min_wins") or 2),
                          "require_held_out": any(c.get("held_out") for c in cases)},
            "budget": {"max_total_tokens": max_total}}


def publication_checks(bundle, cases, outcome):
    """A positive screen is only evidence for the scope of its observed comparisons."""
    if bundle.get("promotion", "capability") != "capability":
        return ["diagnostic packet"]
    wins = [row for row in outcome["pairs"] if row["verdict"] == "win"]
    by_id = {case["case"]: case for case in cases}
    gained = [by_id[row["case"]] for row in wins
              if row["reason"] == "candidate passed, base failed" and row.get("held_out")
              and row["params"].get("reasoning_effort") == "max"]
    source_family = (bundle.get("experiment") or {}).get("source_family")
    transfer = [case for case in gained if case.get("family") and case["family"] != source_family]
    missing = []
    if any(not row.get("confirmation", {}).get("confirmed") for row in wins):
        missing.append("fresh reverse-order confirmation")
    if not source_family or not any(c.get("family") == source_family for c in gained):
        missing.append("fresh Max Thinking capability win in the source family")
    if not transfer:
        missing.append("fresh Max Thinking capability win in another family")
    if not any((c.get("driver") or {}).get("id") == "pi_workspace" and not c["input"].get("resume_messages")
               for c in gained):
        missing.append("fresh end-to-end Max Thinking Pi workspace win")
    if not any(row.get("regression") and row["verdict"] == "tie" and
               row["params"].get("reasoning_effort") == "max" for row in outcome["pairs"]):
        missing.append("retained Max Thinking regression controls")
    if any(row.get("base",{}).get("cached") or row["params"].get("reasoning_effort") != "max"
           or row["verdict"] not in ("win","tie")
           or (row.get("regression") and row["verdict"] != "tie") for row in outcome["pairs"]):
        missing.append("fresh Max Thinking legs and all regression controls retained")
    if not any(row["case"] in {c["case"] for c in gained if c["driver"]["id"]=="pi_workspace"
                               and not c["input"].get("resume_messages")}
               and row["base"].get("pi_session") and row["candidate"].get("pi_session")
               and row["base"]["pi_session"] != row["candidate"]["pi_session"]
               for row in outcome["pairs"]):
        missing.append("two distinct recorded Pi sessions on a fresh workspace win")
    prompts = {research.key(case) for case in gained}
    if len(prompts) != len(gained):
        missing.append("distinct inputs for the fresh capability wins")
    return missing


def _healthy(url, timeout=0.8):
    try:
        with urlopen(url.rstrip("/") + "/health", timeout=timeout) as response:
            return 200 <= response.status < 300
    except Exception:
        return False


def _lease_ports():
    """Ports declared by the lease-server configs, newest file first."""
    ports = []
    lease_dir = ROOT / "lease-server"
    try:
        configs = sorted(lease_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    except Exception:
        return ports
    for path in configs:
        try:
            port = json.loads(path.read_text(encoding="utf-8")).get("port")
        except Exception:
            continue
        if isinstance(port, int) and port not in ports:
            ports.append(port)
    return ports


def resolve_server(*candidates):
    """First candidate that answers /health.

    A lease moves ports between runs, so the recorded URL is a hint, not a contract:
    env, the submission, the lease configs and the usual range are all tried, and a
    dead hint falls through instead of failing the trial on a refused connection.
    """
    urls = []
    for candidate in candidates:
        if candidate:
            urls.append(str(candidate))
    env = os.environ.get("STRATA_TRIAL_SERVER")
    if env:
        urls.append(env)
    urls += [f"http://127.0.0.1:{port}" for port in _lease_ports()]
    urls += [f"http://127.0.0.1:{port}" for port in range(8080, 8085)]
    seen = set()
    for url in urls:
        url = url.rstrip("/")
        if url in seen:
            continue
        seen.add(url)
        if _healthy(url):
            return url
    tried = ", ".join(sorted(seen))
    raise URLError(f"no live Strata lease answered /health (tried {tried})")


def run_trial(trial_id, server_arg=None):
    submission = load_json(ROOT / "trials" / (trial_id + ".json"))
    bundle = submission["bundle"]
    work = ROOT / "trials" / trial_id
    work.mkdir(exist_ok=True)
    state = {"trial_id": trial_id, "status": "running", "stage": "setup", "started_at": time.time(),
             "adapter_id": submission["adapter_id"], "target_parent": submission.get("target_parent"),
             "budget": bundle.get("budget") or {}, "cases": [], "summary": None, "error": None}
    write_json(work / "state.json", state)

    def save():
        write_json(work / "state.json", state)

    server = resolve_server(server_arg, submission.get("server"))
    state["server"] = server
    save()
    model = submission.get("model") or "qwen4-35b-a3b-q4km"
    adapter_id = submission["adapter_id"]
    artifact = None if adapter_id is None else load_json(ROOT / "adapters" / (adapter_id + ".json"))
    max_total = int((bundle.get("budget") or {}).get("max_total_tokens") or 40000)
    default_max_tokens = int(bundle.get("max_tokens") or 1024)
    spent = 0

    # one flat list of (group, case) with group defaults applied
    cases = []
    for group in bundle.get("groups") or []:
        defaults = group.get("defaults") or {}
        group_cases = group.get("cases") or []
        if group.get("cases_ref"):
            ref = str(group["cases_ref"])
            if not ref.startswith("artifact:"):
                raise ValueError("cases_ref must be artifact:<path>")
            snapshot = (submission.get("case_files") or {}).get(ref)
            if snapshot:
                lines = snapshot["content"].splitlines()
            else:
                path = Path(ref[len("artifact:"):])
                if not path.is_absolute():
                    path = ROOT / path
                lines = path.read_text(encoding="utf-8").splitlines()
            for line in lines:
                if line.strip():
                    group_cases.append(json.loads(line))
        for index, case in enumerate(group_cases):
            merged = dict(case)
            merged["driver"] = case.get("driver") or defaults.get("driver")
            merged["graders"] = case.get("graders") or defaults.get("graders")
            merged["group"] = group.get("id")
            merged["case"] = case.get("id") or f"{group.get('id')}-{index}"
            if not isinstance(merged.get("driver"), dict) or merged["driver"].get("id") not in SUPPORTED_DRIVERS:
                raise ValueError(f"case {merged['case']}: unsupported driver")
            if not isinstance(merged.get("graders"), list) or not merged["graders"]:
                raise ValueError(f"case {merged['case']}: no graders")
            for grader in merged["graders"]:
                if grader.get("id") not in SUPPORTED_GRADERS:
                    raise ValueError(f"case {merged['case']}: unsupported grader {grader.get('id')!r}")
            cases.append(merged)
    if not cases:
        raise ValueError("the bundle has no cases")
    try:
        research.validate_design(cases)
    except ValueError as exc:
        state.update(status="invalid",stage="design",error=str(exc),finished_at=time.time())
        save()
        return 1
    if adapter_id:
        runtime = build_identity(server, model).get("trial_runtime")
        try:
            import integrity_check
            try:
                integrity_check.verify()
            except Exception as exc:
                raise ValueError(f"Weight-edit integrity preflight failed: {exc}") from exc
            research.preflight(ROOT, trial_id, submission, cases, artifact, runtime)
            if bundle.get("promotion","capability") == "capability":
                leader_file = ROOT / "leader.json"
                prior = load_json(leader_file) if leader_file.exists() else {}
                if prior.get("adapter_id") != submission.get("target_parent"):
                    raise ValueError("Rebase on the currently published editor")
                if prior.get("adapter_id") and prior.get("trial_runtime") != runtime:
                    raise ValueError("Revalidate parent against this runtime")
                registry = ROOT / "trials" / "regressions" / "core.json"
                if registry.exists():
                    for registered in load_json(registry)["cases"]:
                        if not any(all(c.get(k)==v for k,v in registered.items()) for c in cases):
                            raise ValueError("Registered regression control missing or changed")
                cases.extend(research.retained(ROOT, submission.get("target_parent")))
                research.validate_design(cases)
                if len({c["case"] for c in cases}) != len(cases):
                    raise ValueError("Collision with retained skill id")
            for c in cases:
                c["fresh_replay"] = True
        except ValueError as exc:
            state.update(status="invalid", stage="research_preflight", error=str(exc), finished_at=time.time())
            save()
            return 1
    state["case_count"] = len(cases)
    save()

    # ---- the contract runs the packet ---------------------------------------------
    # validate -> generate -> verdict per pair -> early stop -> export. One executor for
    # submit_trial, quick_eval and pair_think (docs/contract_v2 block below).
    packet = packet_from_manifest(submission, cases, bundle, server, model, max_total, default_max_tokens)
    outcome = evaluate(packet, work_dir=work, state=state, save=save)
    summary = outcome["summary"]
    from trial_feedback import feedback
    summary["next_experiment"] = feedback(outcome.get("pairs") or outcome.get("baseline") or [], work)
    state["summary"] = summary
    state["finished_at"] = time.time()
    state["stage"] = "done"
    state.pop("active_case", None)
    save()
    if (work / "cancel.requested").exists():
        state["status"] = "cancelled"
        save()
        return 0
    if summary.get("status") == "invalid":
        state["status"] = "invalid"
        state["error"] = summary.get("stop_reason")
        save()
        return 1
    if adapter_id is None:
        state["status"] = "invalid" if summary["invalid"] else "failed" if summary["error"] else "baseline"
        if packet.get("local_replay") and (summary.get("stop_reason") or len(outcome.get("baseline",[]))!=len(cases)):
            state["status"]="invalid"
        if state["status"] != "baseline":
            state["error"] = next((row["reason"] for row in outcome.get("baseline") or []
                                   if row["verdict"] in {"invalid", "error"}), summary.get("stop_reason"))
        write_json(work / "result.json", {"trial_id": trial_id, "summary": summary,
                                          "baseline": outcome.get("baseline") or [],
                                          "contract": CONTRACT_VERSION})
        save()
        return int(state["status"] != "baseline")
    if not summary.get("passed"):
        state["status"] = "failed"
        write_json(work / "result.json", {"trial_id": trial_id, "summary": summary,
                                          "pairs": outcome["pairs"], "stop_reason": summary.get("stop_reason"),
                                          "contract": CONTRACT_VERSION})
        save()
        return 1

    decision = {"kind": "trial_decision", "status": "passed", "adapter_id": adapter_id,
                "target_parent": submission.get("target_parent"),
                "submission_id": trial_id, "bundle_sha256": submission["bundle_sha256"],
                "hypothesis": submission.get("hypothesis"),
                "summary": summary, "decided_at": time.time(),
                "server": server, "model": model}
    decision_id = record_id(decision)
    path = ROOT / "trials" / (decision_id + ".json")
    if not path.exists():
        temp = path.with_suffix(".tmp")
        temp.write_text(encode(decision) + "\n", encoding="utf-8")
        temp.replace(path)
    leader = {"adapter_id": adapter_id, "trial_id": decision_id, "submission_id": trial_id,
              "decided_at": decision["decided_at"]}
    missing = publication_checks(bundle, cases, outcome)
    leader_path = ROOT / "leader.json"
    previous = load_json(leader_path) if leader_path.is_file() else {}
    if previous.get("adapter_id") != submission.get("target_parent"):
        missing.append("candidate must descend from the current published leader")
    if summary.get("identity", {}).get("trial_runtime") != runtime or not runtime or build_identity(server,model).get("trial_runtime") != runtime:
        missing.append("stable runtime identity")
    if not missing:
        # Recheck exposure after a long run, including probes made while it ran.
        try:
            research.preflight(ROOT, trial_id, submission, cases, artifact, runtime)
        except ValueError as exc:
            missing.append(str(exc))
    if not missing:
        leader.update(trial_runtime=runtime, trunk=artifact["model"])
        gained = {p["case"] for p in outcome["pairs"] if p["verdict"]=="win" and p["held_out"]}
        receipt = dict(leader, parent=submission.get("target_parent"),
                       skills=[c for c in cases if c["case"] in gained])
        write_json(ROOT / "trials" / "accepted" / (adapter_id+".json"), receipt)
        write_json(ROOT / "leaders" / (runtime+".json"), leader)
        write_json(ROOT / "leader.json", leader)
        if ROOT == research.ROOT:
            try:
                state["bound_editors"] = research.bind_active_editor(
                    Path.home()/".pi"/"agent", leader, server, model, write_json)
            except (OSError,ValueError) as exc:
                state["binding_error"] = str(exc)
    else:
        leader = None
    state["decision_trial_id"] = decision_id
    state["leader"] = leader
    state["publication_missing"] = missing
    state["published"] = bool(leader)
    state["status"] = "passed"
    write_json(work / "result.json", {"trial_id": trial_id, "decision_id": decision_id,
                                      "summary": summary, "pairs": outcome["pairs"],
                                      "contract": CONTRACT_VERSION})
    save()
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial_id")
    parser.add_argument("--server", default=None)
    args = parser.parse_args()
    work = ROOT / "trials" / args.trial_id
    try:
        with serial_trial(work) as acquired:
            if acquired:
                return run_trial(args.trial_id, args.server)
            state = load_json(work / "state.json")
            state.update(status="cancelled", stage="done", finished_at=time.time())
            write_json(work / "state.json", state)
            return 0
    except Exception as exc:   # a crash must be visible in trial_result, not leave "running"
        work.mkdir(parents=True, exist_ok=True)
        path = work / "state.json"
        try:
            state = load_json(path)
        except (OSError, ValueError):
            state = {"trial_id": args.trial_id, "cases": []}
        state.update({"status": "failed", "stage": "error", "error": repr(exc),
                      "finished_at": time.time()})
        write_json(path, state)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
