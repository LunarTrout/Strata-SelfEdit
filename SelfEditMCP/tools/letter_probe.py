"""Cheap answer-commitment probe over cached traces.

The expensive part of a trial is generation: a max-thinking case costs 1-4 minutes and
thousands of tokens.  Most of that is spent writing a reasoning trace; the decision that
actually decides the case is the single token after "Answer:".  This tool replays each
cached trace (from the per-case parent cache) as a prefix, asks the engine for one token
with top-20 logprobs, and reports where the answer distribution sits.

That turns "does this direction change the outcome" from a 4-minute question into a
1-second one, which is what makes a direction search affordable.  It reads the base
engine directly (STRATA_SELFEDIT_SERVER, default :8082) so a live factored edit applied
with apply_factored_live shows up here immediately.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import server  # noqa: E402  (project module: cache key + paths)

SERVER = os.environ.get("STRATA_SELFEDIT_SERVER", "http://127.0.0.1:8082")
LETTERS = ("A", "B", "C", "D", "E", "F", "G", "H")


def cache_path(case):
    return server.BENCH_ROOT / "cache" / (server._bench_key(case) + ".json")


def load_trace(case):
    path = cache_path(case)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8")).get("result") or {}


def answer_prefix(prompt, trace):
    """Prompt + the model's own trace cut at the final answer, ending with 'Answer:'."""
    text = (trace.get("content") or "").strip()
    if not text:
        return prompt.rstrip() + "\n\nAnswer:"
    cut = None
    for marker in ("Answer:", "answer:", "**Answer", "Final answer"):
        idx = text.rfind(marker)
        if idx > 0 and (cut is None or idx < cut):
            cut = idx
    if cut is None:
        match = re.search(r"\(\s*[A-H]\s*\)\s*$", text)
        cut = match.start() if match else max(0, len(text) - 600)
    return prompt.rstrip() + "\n\n" + text[:cut].rstrip() + "\n\nAnswer:"


def letter_probs(prefix, timeout=300):
    body = {"messages": [{"role": "user", "content": prefix}], "max_tokens": 1,
            "temperature": 0.0, "logprobs": True, "top_logprobs": 20}
    request = urllib.request.Request(SERVER.rstrip("/") + "/v1/chat/completions",
                                     json.dumps(body).encode(), {"Content-Type": "application/json"},
                                     method="POST")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read())
    choice = (payload.get("choices") or [{}])[0]
    content = ((choice.get("logprobs") or {}).get("content") or [{}])[0]
    entries = content.get("top_logprobs") or []
    probs = {}
    for entry in entries:
        raw = entry.get("token") or ""
        for letter in LETTERS:
            if raw.strip() in (letter, "(" + letter, "(" + letter + ")", letter + ")"):
                probs[letter] = max(probs.get(letter, -99.0), float(entry.get("logprob", -99.0)))
    return probs, (content.get("token") or ""), (payload.get("usage") or {})


def score(probs, want):
    if not probs:
        return None
    ranked = sorted(probs.items(), key=lambda kv: kv[1], reverse=True)
    correct = want if want in probs else None
    best_wrong = max((v for k, v in ranked if k != correct), default=None)
    return {"top": ranked[0][0], "top_lp": round(ranked[0][1], 3),
            "correct_lp": (round(probs[correct], 3) if correct else None),
            "margin": (round(probs[correct] - best_wrong, 3) if correct and best_wrong is not None else None),
            "p_correct": (round(2.718281828 ** probs[correct], 4) if correct else None),
            "ranking": [k for k, _ in ranked]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--suite", default="bbeh23")
    parser.add_argument("--max-cases", type=int, default=0)
    parser.add_argument("--tag", default="probe")
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    suite = json.loads((server.BENCH_ROOT / (args.suite + ".json")).read_text(encoding="utf-8"))
    cases = suite["cases"][: args.max_cases or None]
    rows, skipped = [], []
    for case in cases:
        trace = load_trace(case)
        if trace is None:
            skipped.append(case["id"])
            continue
        want = str(case["target"]).strip().strip("()")
        try:
            probs, first, usage = letter_probs(answer_prefix(case["input"], trace))
        except Exception as exc:  # transport/protocol problem: report, do not fake a row
            rows.append({"case": case["id"], "error": str(exc)[:200]})
            continue
        row = {"case": case["id"], "want": want, "first_token": first,
               "prompt_tokens": usage.get("prompt_tokens"), "letters": probs}
        row.update(score(probs, want) or {"error": "no letter logprobs in top-20"})
        rows.append(row)
        print(json.dumps(row, ensure_ascii=False), flush=True)

    scored = [r for r in rows if r.get("margin") is not None]
    summary = {"tag": args.tag, "suite": args.suite, "scored": len(scored), "rows": len(rows),
               "skipped_no_trace": skipped,
               "argmax_correct": sum(1 for r in scored if r["top"] == r["want"]),
               "mean_margin": round(sum(r["margin"] for r in scored) / len(scored), 3) if scored else None}
    print("SUMMARY " + json.dumps(summary, ensure_ascii=False), flush=True)
    out = Path(args.out) if args.out else ROOT / "trials" / "harness" / f"probe-{args.tag}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"artifact {out}")


if __name__ == "__main__":
    main()
