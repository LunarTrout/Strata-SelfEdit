"""Letter margins over a suite in one prefill per case (no generation).

For each cached case the tool rebuilds the exact prompt the harness sent
(`BENCH_PREFIX + input + "\\n\\nFinal answer:"` as one user message, thinking on),
re-encodes prompt and the model's own trace with the engine tokenizer, and asks
`projection_tools.answer_margin` for the A-H logits at the answer slot.

The answer slot is the model's own commitment point: the trace is cut right
after the "(" that opens the final letter, so the next predicted token is the
letter itself. Cases whose trace does not end in a bracketed letter get the
opener appended instead (mode "force").

Validity gate: the re-encoded prompt must have exactly `usage.prompt_tokens`
tokens. A mismatch means the reconstruction is not the text the engine saw, and
the numbers are not comparable across legs.

    python tools/margin_sweep.py --suite bbeh23 --out trials/margins/m1.json
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

BENCH_PREFIX = ("Answer the following problem. Show your work, then put only the final answer on "
                "the last line, with no bold or extra words.\n\n")
LETTERS = tuple("ABCDEFGH")


def load_cases(suite):
    data = json.loads((ROOT / "bench" / f"{suite}.json").read_text(encoding="utf-8"))
    return data["cases"], data.get("note", "")


PACK_TEMPLATE = ROOT.parent / "models" / "qwen4" / "pack" / "tokenizer" / "chat_template.jinja"


def load_cache(effort=None):
    """case id -> most recent cached result, from the leg the engine actually ran.

    The live engine renders with the pack's chat template, so a prompt is only comparable to a
    cached leg that used the same template and the same reasoning effort."""
    newest = {}
    directory = ROOT / "bench" / "cache"
    if effort:
        directory = directory / f"effort-{effort}"
    for path in directory.glob("*.json"):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        case_id = record.get("case")
        if not case_id:
            continue
        stamp = path.stat().st_mtime
        if case_id not in newest or stamp > newest[case_id][0]:
            newest[case_id] = (stamp, record["result"])
    return {case_id: result for case_id, (_, result) in newest.items()}


def answer_line(text):
    lines = [line for line in str(text or "").strip().splitlines() if line.strip()]
    return lines[-1].strip() if lines else ""


def cut_at_letter(content):
    """(prefix, letter) when the trace ends by opening a bracketed letter."""
    line = answer_line(content)
    for index in range(len(line) - 1, -1, -1):
        if line[index] == "(":
            letter = line[index + 1: index + 2].upper()
            if letter in LETTERS:
                head = content[: len(content) - len(line) + index + 1]
                return head, letter
            break
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", default="bbeh23")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--cases", default="", help="comma separated ids; default every letter case")
    ap.add_argument("--all-cases", action="store_true", help="measure every case, forcing the opener")
    ap.add_argument("--letters", default="ABCDEFGH")
    ap.add_argument("--dry-run", action="store_true", help="tokenize and verify prompts, skip the engine")
    ap.add_argument("--effort", default=None, help="engine reasoning effort of the leg (xhigh|high|low|off)")
    args = ap.parse_args()

    import projection_tools as PT
    from mk_tokens import load_tokenizer
    from serve.frontend import ChatTemplate

    tokenizer = load_tokenizer()
    template = ChatTemplate(PACK_TEMPLATE.read_text(encoding="utf-8"))
    cases, note = load_cases(args.suite)
    cache = load_cache(args.effort)
    wanted = {value.strip() for value in args.cases.split(",") if value.strip()}

    rows = []
    for case in cases:
        case_id = case["id"]
        if wanted and case_id not in wanted:
            continue
        result = cache.get(case_id)
        if not result or result.get("error"):
            rows.append({"case": case_id, "status": "no-cache"})
            continue
        content = result.get("content") or ""
        usage = result.get("usage") or {}
        prompt = BENCH_PREFIX + case["input"] + "\n\nFinal answer:"
        kw = {"reasoning_effort": args.effort} if args.effort else {}
        rendered = template.render([{"role": "user", "content": prompt}], None, True, **kw)
        prompt_ids = tokenizer.encode(rendered, parse_special=True)
        expected = usage.get("prompt_tokens")
        head, emitted = cut_at_letter(content)
        mode = "cut"
        if head is None:
            if not args.all_cases:
                rows.append({"case": case_id, "status": "no-letter-slot",
                             "emitted": answer_line(content), "target": case["target"]})
                continue
            head, mode = content + "\n\nFinal answer: (", "force"
        trace_ids = tokenizer.encode(head, parse_special=False) if head else []
        ids = prompt_ids + trace_ids
        if len(ids) > 8192:
            keep = 8192 - len(prompt_ids)
            if keep <= 0:
                rows.append({"case": case_id, "status": "prompt-over-8192"})
                continue
            ids = prompt_ids + trace_ids[-keep:]
            mode += "+tail-truncated"
        row = {"case": case_id, "status": "ok", "mode": mode, "emitted": emitted,
               "target": case["target"], "tokens": len(ids), "prompt_tokens": len(prompt_ids),
               "expected_prompt_tokens": expected,
               "prompt_exact": len(prompt_ids) == expected if expected else None}
        try:
            if args.dry_run:
                margin = {"top": "-", "ranking": []}
            else:
                margin = PT.answer_margin(tokens=ids, letters=tuple(args.letters))
            row.update(margin)
        except Exception as exc:  # the engine is busy or the surface is off
            row = {"case": case_id, "status": "margin-failed", "error": f"{type(exc).__name__}: {exc}"[:400]}
        rows.append(row)
        print(json.dumps({key: row.get(key) for key in
                          ("case", "status", "emitted", "top", "ranking", "prompt_exact", "tokens")},
                         ensure_ascii=False), flush=True)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    payload = {"suite": args.suite, "note": note, "rows": rows}
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    ok = [row for row in rows if row["status"] == "ok"]
    exact = [row for row in ok if row.get("prompt_exact") is True]
    print(f"[sweep] measured={len(ok)} prompt_exact={len(exact)} skipped="
          f"{len(rows) - len(ok)} out={args.out}", flush=True)


if __name__ == "__main__":
    main()
