"""Cycle tools: reference-checked alignment, same-prefix causal test, bench legs, flip table.

Everything here is deliberately independent of the model: the shuffled_objects reference is a
plain simulator over the case text, and the prefix test scores the model's *stated state* against
that simulator, not against its own prose.

Registered into server.TOOLS as reference_align / prefix_test / bench_measure / flip_table.
"""
from __future__ import annotations

import json
import math
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import server  # noqa: E402

PAIR = re.compile(r"([A-Z][a-z]+)\s*(?:–|-|—|↔)\s*([A-Z][a-z]+)")
OP_PAT = re.compile(
    r"(?:First|Then|Finally), ([A-Z][a-z]+) and ([A-Z][a-z]+) (switch partners|discuss something)\."
    r"|Then, nothing happens for a while\."
)


# ---------------------------------------------------------------- reference
def case_of(case_input: str):
    """Split a shuffled_objects prompt into initial pairs and typed operations."""
    head, _, rest = case_input.partition("Throughout")
    body = rest.split("At the end", 1)[0] if rest else case_input
    init = {}
    for a, b in re.findall(r"([A-Z][a-z]+) is dancing with ([A-Z][a-z]+)", head):
        init[a], init[b] = b, a          # symmetric: partners are people too
    ops, end = [], 0
    for m in OP_PAT.finditer(body):
        if m.group(0).startswith("Then, nothing"):
            ops.append({"i": len(ops), "a": "", "b": "", "kind": "noop", "text": m.group(0)})
        else:
            kind = "swap" if m.group(3) == "switch partners" else "noop"
            ops.append({"i": len(ops), "a": m.group(1), "b": m.group(2), "kind": kind,
                        "text": m.group(0)})
        end = m.end()
    return init, ops, len(head) + (1 if rest else 0) + end


def sim(init, ops, upto=None):
    """Partners are symmetric: a swap must re-point all four people, not just the two named."""
    s = dict(init)
    for op in ops[: (len(ops) if upto is None else upto)]:
        if op["kind"] == "swap":
            a, b = op["a"], op["b"]
            pa, pb = s.get(a), s.get(b)
            if pa is None or pb is None or pa == pb:
                continue
            s[a], s[b] = pb, pa
            s[pa], s[pb] = b, a
    return s


def render_pairs(state):
    seen, out = set(), []
    for a, b in sorted(state.items()):
        if (b, a) in seen or a == b:
            continue
        seen.add((a, b))
        out.append(f"{a}–{b}")
    return ", ".join(out)


def pairset(state):
    return frozenset(frozenset((a, b)) for a, b in state.items() if a != b)


def letter_of(state, who, options):
    partner = state.get(who)
    for k, v in options.items():
        if v == partner:
            return f"({k})"
    return None


def _trace_index(effort=None):
    """Every cached trace as {case_id: (path, mtime)}, newest wins.

    Cache keys are a hash of the case text AND the model name, so renaming the model orphans
    every stored trace even though the file is still there. Indexing by case id keeps
    reference_align working across model renames.
    """
    cache = server.BENCH_ROOT / "cache"
    directories = [cache / f"effort-{effort}"] if effort else []
    directories.append(cache)
    index = {}
    for directory in directories:
        if not directory.is_dir():
            continue
        for path in directory.glob("*.json"):
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            case = payload.get("case") if isinstance(payload, dict) else None
            if not isinstance(case, str):
                continue
            stamp = path.stat().st_mtime
            if case not in index or stamp > index[case][1]:
                index[case] = (path, stamp)
    return index


def _trace_text(suite, case, effort):
    key = server._bench_key(case, effort)
    exact = server.BENCH_ROOT / "cache" / (f"effort-{effort}" if effort else "") / f"{key}.json"
    candidates = [exact]
    for path in candidates:
        if path.is_file():
            payload = json.loads(path.read_text(encoding="utf-8"))
            text = ((payload.get("result") or {}).get("content") or "")
            return text, str(path)
    return None, None


def _claims(trace):
    """(line_no, raw_line, [(x, y), ...]) for every state claim in a free-form trace."""
    out = []
    for n, line in enumerate(trace.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("**Key") or s.startswith("STATE"):
            continue
        body = s
        m = re.match(r"^[-*]\s*([A-Z][a-z]+)↔([A-Z][a-z]+)\s*[:,]?\s*", body)
        if m:                                    # the "A↔B:" part names the op, not a claim
            body = body[m.end():]
        body = body.replace("↔", " ")            # "X↔Y" is always an operation, never a state claim
        body = body.split("State:", 1)[-1] if "State:" in body else body
        pairs = list(dict.fromkeys((a, b) for a, b in PAIR.findall(body) if a != b))
        if pairs:
            out.append((n, s, pairs))
    return out


def _claim_ok(state, x, y):
    """A claim holds if the two names are partners in the state (either name may be a partner)."""
    return frozenset((x, y)) in pairset(state)


def reference_align(suite="bbeh23", case_id="shuffled_objects-0", effort="xhigh", window=40):
    """Locate the last confirmed prefix and the first false state claim in a stored trace."""
    cases = {c["id"]: c for c in json.loads(
        (server.BENCH_ROOT / f"{suite}.json").read_text(encoding="utf-8"))["cases"]}
    case = cases[case_id]
    init, ops, _ = case_of(case["input"])
    options = dict(re.findall(r"\(([A-G])\) ([A-Z][a-z]+)", case["input"]))
    final = sim(init, ops)
    ref_ok = letter_of(final, "Claire", options) == case["target"]
    trace, trace_path = _trace_text(suite, case, effort)
    report = {"case": case_id, "ops": len(ops), "swaps": sum(o["kind"] == "swap" for o in ops),
              "reference_final": letter_of(final, "Claire", options), "target": case["target"],
              "reference_ok": ref_ok, "trace": trace_path}
    if not trace:
        available = sorted(_trace_index(effort))
        report["error"] = ("no stored trace for %s at effort=%s. Traces on disk: %s. Generate one "
                           "with bench_measure (same suite and effort), then retry."
                           % (case_id, effort or "default",
                              ", ".join(available[:12]) if available else "none"))
        return report
    cursor, last_confirmed, first_error = 0, None, None
    states = {}

    def st(j):
        if j not in states:
            states[j] = sim(init, ops, j)
        return states[j]

    for n, line, pairs in _claims(trace):
        # all pairs of one line must hold in the SAME state snapshot
        hit = next((j for j in range(cursor, min(cursor + window, len(ops)) + 1)
                    if all(_claim_ok(st(j), x, y) for x, y in pairs)), None)
        if hit is None:
            x, y = next(((x, y) for x, y in pairs if not _claim_ok(st(cursor), x, y)), pairs[0])
            nxt = next((o for o in ops[cursor:] if x in (o["a"], o["b"]) or y in (o["a"], o["b"])),
                       None)
            first_error = {"line": n, "claim": f"{x}–{y}", "text": line[:300],
                           "prefix_ops": cursor, "true_state": render_pairs(st(cursor)),
                           "expected": f"{x}–{st(cursor).get(x)}",
                           "next_dependent_op": None if not nxt else
                           {"i": nxt["i"], "text": nxt["text"]}}
            break
        cursor = hit
        last_confirmed = {"line": n, "pairs": pairs, "ops_consumed": cursor}
    report["last_confirmed"] = last_confirmed
    report["first_error"] = first_error
    report["true_state_at_prefix"] = render_pairs(sim(init, ops, cursor))
    return report


# ---------------------------------------------------------------- prefix test
def _history(case_input, k):
    """The prompt truncated right after operation k (0-based count), keeping wording intact."""
    head, sep, rest = case_input.partition("Throughout")
    body = rest.split("At the end", 1)[0] if rest else case_input
    ends = [m.end() for m in OP_PAT.finditer(body)]
    cut = ends[k - 1] if k else 0
    return head + sep + body[:cut], body[ends[k - 1] if k else 0:]


def _prefix_test_run(case_id="shuffled_objects-0", suite="bbeh23", k=12, n=6, state="correct",
                     state_override=None, adapter=None, effort="xhigh", max_tokens=500):
    """Continue a trajectory from the same pre-error prefix under a given state assumption.

    state: 'correct' (simulated), 'drift' (two partners swapped, mimicking consolidation loss) or
    'none' (no state block at all).  Same prompt, same budget for every variant; the score is the
    exact pair set after the next n operations, checked against the simulator.
    """
    cases = {c["id"]: c for c in json.loads(
        (server.BENCH_ROOT / f"{suite}.json").read_text(encoding="utf-8"))["cases"]}
    case = cases[case_id]
    # The simulator only understands the shuffled-pairs family; anything else used to die with a bare
    # IndexError deep inside, which reads like an engine fault rather than an unsupported case.
    try:
        init, ops, _ = case_of(case["input"])
    except Exception as exc:
        raise ValueError(f"prefix_test supports only shuffled-pairs cases; {case_id} is not one ({exc})")
    if len(ops) < k + n:
        raise ValueError(f"prefix_test needs at least k+n={k + n} operations; {case_id} has {len(ops)}")
    hist, _ = _history(case["input"], k)
    tail = ops[k: k + n]
    truth = sim(init, ops, k + n)
    st = sim(init, ops, k)
    block = None
    if state_override:
        block = state_override
    elif state == "correct":
        block = render_pairs(st)
    elif state == "drift":
        drift = dict(st)
        names = sorted(drift)[:2]
        drift[names[0]], drift[names[1]] = drift[names[1]], drift[names[0]]
        block = render_pairs(drift)
    prompt = ("Answer the following problem.\n\n" + hist +
              (f"\n\nSo far, after the operations above, the pairs are: {block}." if block else "") +
              "\n\nRemaining operations:\n" + "\n".join(o["text"] for o in tail) +
              "\n\nWrite the seven pairs after these operations, one per line as 'Name–Name', "
              "then put Claire's partner on the last line as 'Final: <name>'.")
    res = server._bench_chat(prompt, adapter, max_tokens, timeout=1800, _retries=3, effort=effort)
    got = res.get("content") or ""
    pairs = {}
    for a, b in PAIR.findall(got):
        if a != b:
            pairs[a] = b
    final_m = re.search(r"Final:\s*\(?([A-Z][a-z]+)\)?", got)
    claire = final_m.group(1) if final_m else pairs.get("Claire")
    exact = pairset(pairs) == pairset(truth)
    return {"case": case_id, "k": k, "n": n, "state": state, "prefix_state": block,
            "truth_after": render_pairs(truth), "claire": claire, "claire_ok": claire == truth["Claire"],
            "pairs_ok": bool(exact), "tokens": (res.get("usage") or {}).get("completion_tokens"),
            "elapsed_s": res.get("elapsed_s"), "applied": res.get("applied"),
            "error": res.get("error"), "prompt_chars": len(prompt),
            "got": got[-1500:]}


def prefix_test(case_id="shuffled_objects-0", suite="bbeh23", k=12, n=6, state="correct",
                state_override=None, adapter=None, effort="xhigh", max_tokens=500, wait_seconds=15):
    """Same-prefix causal roll, run as a background job.

    One thinking roll at max effort takes minutes, which is well past the MCP client's 60 s
    request timeout; the job keeps running and job_status holds the verdict.
    """
    options = {"case_id": case_id, "suite": suite, "k": k, "n": n, "state": state,
               "state_override": state_override, "adapter": adapter, "effort": effort,
               "max_tokens": max_tokens}
    return server.start_job("prefix_test", _prefix_test_run, options, wait_seconds=wait_seconds,
                            note="poll job_status(job_id); the roll keeps running after the call returns")


# ---------------------------------------------------------------- bench legs
def bench_measure(suite="bbeh23", cases=None, adapter=None, effort=None, tag=None, max_seconds=600):
    """One resumable bench leg: base (adapter=None) or a candidate.  Writes the usual JSON."""
    data = json.loads((server.BENCH_ROOT / f"{suite}.json").read_text(encoding="utf-8"))
    pool = data["cases"]
    if cases:
        want = set(cases)
        pool = [c for c in pool if c["id"] in want]
    cache_root = server.BENCH_ROOT / "cache"
    cache_dir = cache_root if not effort else cache_root / f"effort-{effort}"
    cache_dir.mkdir(parents=True, exist_ok=True)
    tag = tag or (adapter or (effort or "default"))
    name = f"{'cand' if adapter else 'base'}-{suite}-{tag}.json"
    out_path = ROOT / "trials" / "harness" / name
    prev = {}
    signature = dict(adapter=adapter, suite=suite, effort=effort,
                     inputs=[server._bench_key(c,effort) for c in pool])
    if out_path.is_file():
        saved=json.loads(out_path.read_text(encoding="utf-8"))
        if saved.get("signature") != signature:
            raise ValueError("Old or incompatible screening record. Choose a new tag.")
        prev={r["id"]:r for r in saved["rows"]}
    started, rows = time.time(), []
    for case in pool:
        if time.time() - started > max_seconds:
            break
        if adapter and case["id"] in prev and not prev[case["id"]].get("error"):
            continue
        key = server._bench_key(case, effort)
        path = cache_dir / f"{key}.json"
        base_ok = None
        if path.is_file():
            b = json.loads(path.read_text(encoding="utf-8"))["result"]
            base_ok = (not b.get("error")) and server._norm_answer(
                server._answer_line(b.get("content") or "")) == server._norm_answer(case["target"])
        if not adapter and path.is_file():
            got = server._answer_line(json.loads(path.read_text(encoding="utf-8"))["result"].get("content") or "")
            rows.append({"id": case["id"], "ok": bool(base_ok), "cached": True, "got": got,
                         "target": case["target"]})
            continue
        prompt = ("Answer the following problem. Show your work, then put only the final answer on "
                  "the last line, with no bold or extra words.\n\n" + case["input"] + "\n\nFinal answer:")
        # Carry the case's own sampling and reasoning budget so a bench leg matches trials_runner.
        res = server._bench_chat(prompt, adapter, case.get("max_tokens", 1100), timeout=3600,
                                 _retries=4, effort=effort,
                                 sampling=case.get("sampling"),
                                 reasoning_budget=case.get("reasoning_budget_tokens"))
        got = server._answer_line(res.get("content") or "")
        ok = (not res.get("error")) and server._norm_answer(got) == server._norm_answer(case["target"])
        tok = (res.get("usage") or {}).get("completion_tokens")
        if not adapter and not res.get("error"):
            path.write_text(json.dumps({"case": case["id"], "result": res}, ensure_ascii=False) + "\n",
                            encoding="utf-8")
        rows.append({"id": case["id"], "ok": bool(ok), "base_ok": base_ok, "tokens": tok,
                     "max_tokens": case.get("max_tokens"), "finish": res.get("finish"),
                     "truncated": bool(tok and case.get("max_tokens") and tok >= int(case["max_tokens"]) - 20)
                     or res.get("finish") == "length", "elapsed_s": res.get("elapsed_s"),
                     "applied": res.get("applied"), "got": got, "target": case["target"],
                     "error": res.get("error")})
    for r in rows:
        prev[r["id"]] = r
    merged = sorted(prev.values(), key=lambda r: r["id"])
    payload = {"signature": signature, "suite": suite, "effort": effort, "adapter": adapter, "server": server.TRIAL_SERVER,
               "passed": sum(1 for r in merged if r.get("ok")), "total": len(merged),
               "rows": merged, "ts": time.time()}
    out_path.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    return {"file": str(out_path), "seen": len(rows), "pass": sum(1 for r in rows if r.get("ok")),
            "fail": sum(1 for r in rows if not r.get("ok")), "total": len(merged),
            "rows": rows}


def flip_table(a_path, b_path, held=None):
    """Gained / lost / kept between two result files (b relative to a)."""
    def load(p):
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        return {r["id"]: bool(r.get("ok")) for r in d.get("rows", d.get("cases", []))}
    A, B = load(a_path), load(b_path)
    ids = sorted(set(A) & set(B))
    if held:
        h = set(held)
        ids = [i for i in ids if i in h]
    gained = [i for i in ids if B[i] and not A[i]]
    lost = [i for i in ids if A[i] and not B[i]]
    return {"n": len(ids), "a_pass": sum(A[i] for i in ids), "b_pass": sum(B[i] for i in ids),
            "gained": gained, "lost": lost, "delta": len(gained) - len(lost)}


# ---------------------------------------------------------------- table cases
def suite_case(suite, case_id):
    data = json.loads((server.BENCH_ROOT / f"{suite}.json").read_text(encoding="utf-8"))
    for case in data["cases"]:
        if case["id"] == case_id:
            return case
    raise KeyError(f"{suite}: no case {case_id}")


def buggy_table(case):
    """Parse a buggy_tables row-major dump: row i (0-based) carries i+1 appended noise values."""
    text = case["input"]
    body = text[text.index("[") + 1:text.rindex("]")]
    tokens = [t.strip() for t in body.split(",")]
    header, rest = tokens[:18], tokens[18:]
    rows, pos = [], 0
    while pos + 18 <= len(rest):
        i = len(rows)
        rows.append(dict(zip(header, rest[pos:pos + 18])))
        pos += 18 + (i + 1)
    return header, rows, pos == len(rest)


def _num(value):
    if value in (None, "null"):
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _stdev(values, sample=True):
    if not values:
        return None
    if len(values) == 1:
        return 0.0
    mean = sum(values) / len(values)
    dof = len(values) - 1 if sample else len(values)
    return math.sqrt(sum((v - mean) ** 2 for v in values) / dof)


def table_solve(case_id="buggy_tables-0", suite="bbeh23"):
    """Independent answer for a buggy_tables case, plus the intermediate values a correct run needs."""
    case = suite_case(suite, case_id)
    header, rows, exact = buggy_table(case)
    qual = []
    for i, row in enumerate(rows):
        burned, eaten = _num(row["calories_burned"]), _num(row["calories_consumed"])
        if burned is not None and eaten is not None and eaten < 1800 and burned < 800:
            qual.append(i)
    study = [_num(rows[i]["study_minutes"]) for i in qual]
    music = [_num(rows[i]["music_listening_minutes"]) for i in qual]
    study = [v for v in study if v is not None]
    music = [v for v in music if v is not None]
    sp, mp = _stdev(study, True), _stdev(music, True)
    return {"parse_exact": exact, "rows": len(rows), "qualifying": qual,
            "study": study, "music": music,
            "study_stdev_sample": round(sp, 4), "music_stdev_sample": round(mp, 4),
            "diff_sample": round(abs(sp - mp), 2), "diff_pop": round(abs(_stdev(study, False) - _stdev(music, False)), 2),
            "target": case["target"], "qualifying_values": [(i, rows[i]["study_minutes"], rows[i]["music_listening_minutes"]) for i in qual]}


def _step3_block(solved, style="table"):
    pairs = solved["qualifying_values"]
    if style == "table":
        body = ["| Row | study_minutes | music_listening_minutes |", "|-----|--------------|------------------------|"]
        body += [f"| {i} | {s} | {m} |" for i, s, m in pairs]
        return "## Step 3: Extract Values\n\n**20 qualifying rows.**\n\n" + "\n".join(body) + "\n\n"
    if style == "prose":
        body = "; ".join(f"row {i} gives study {s} and music {m}" for i, s, m in pairs)
        return ("## Step 3: Extract Values\n\nThe twenty qualifying rows provide the following figures: "
                + body + ". Collecting them by column, study_minutes has "
                f"{len(solved['study'])} values and music_listening_minutes has {len(solved['music'])} values.\n\n")
    raise ValueError(style)


def continue_probe(case_id="buggy_tables-0", suite="bbeh23", effort="off", mode="orig",
                   max_tokens=1200, adapter=None, cut="## Step 3", style="table", use_prefix=True):
    """Same-prefix continuation with one intermediate step substituted.

    mode=orig keeps the trace's own Step 3 block; mode=fixed swaps in the reference-checked values;
    mode=paraphrase carries the same numbers in prose (format control). Everything else is identical.
    """
    case = suite_case(suite, case_id)
    trace, path = _trace_text(suite, case, effort)
    if cut not in trace:
        raise ValueError(f"cut marker {cut!r} not in {path}")
    start = trace.index(cut)
    prefix = trace[:start]
    rest = trace[start:]
    orig_block = rest[:rest.index("## Step 4")] if "## Step 4" in rest else rest
    solved = table_solve(case_id, suite)
    if mode == "orig":
        block = orig_block
    elif mode == "none":
        block = ""
    elif mode == "fixed":
        block = _step3_block(solved, "table")
    elif mode == "paraphrase":
        block = _step3_block(solved, "prose")
    else:
        raise ValueError(mode)
    prompt = (case["input"] + "\n\n---\n\nI already worked through the first steps. Here is my work so far:\n\n"
              + (prefix if use_prefix else "") + block + "\nContinue from exactly this point and finish the computation, then give the "
              "final answer.\n")
    started = time.time()
    res = server._bench_chat(prompt, adapter, int(max_tokens), effort=effort)
    content = res.get("content") or ""
    numbers = re.findall(r"\b\d+\.\d+\b", content)
    used = [n for n in ("26.3171", "26.32", "27.0", "11.8257", "11.83", "12.13", "14.49", "14.87") if n in content]
    return {"mode": mode, "finish": res.get("finish"), "usage": res.get("usage"), "elapsed_s": res.get("elapsed_s"),
            "content": content, "answers": numbers[-3:], "markers": used,
            "target": solved["target"], "prefix_chars": len(prefix), "block_chars": len(block),
            "reparsed": ("## Step 3" in content or "qualifying rows" in content)}
