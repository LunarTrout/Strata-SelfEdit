"""Capture contrast rows on IDENTICAL prefixes: the same prompt with and without a checking instruction.

Cross-prompt deltas measure how different inputs are, not what an instruction changes (lesson 325), so each
pair here shares one base prompt and differs only by the appended instruction. Rows are captured at the last
prefill position of each variant on the resident engine.
"""
import json
import pathlib
import subprocess
import sys
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SERVER = "http://127.0.0.1:8083"
ADAPTER = "3c2937a7e9b5bf87cf950e61"
LAYER = 23
INSTRUCTION = ("\nBefore answering, re-check every step against the stated constraints and correct any "
               "step that violates them.\n")


def tokenizer():
    from tools.mk_tokens import load_tokenizer
    return load_tokenizer()


def capture(tok, text, tag):
    ids = tok.encode(text)
    if len(ids) < 8:
        return {"tag": tag, "error": "prompt too short"}
    parent = ROOT / "trials" / "projection" / uuid.uuid4().hex
    parent.mkdir(parents=True)
    (parent / "prompt.tokens").write_text(",".join(map(str, ids)), encoding="ascii")
    out = parent / "output"
    command = [sys.executable, str(ROOT / "probe-paired.py"), ADAPTER, str(parent / "prompt.tokens"),
               "--hot-server", SERVER, "--cases", "base", "--max-new", "1",
               "--projection-layer", str(LAYER), "--projection-position", str(len(ids) - 2),
               "--projection-operation", "qsa_output", "--out", str(out)]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    row = out / "00-base.before.f32"
    if not row.is_file():
        return {"tag": tag, "error": (done.stderr or "")[-200:]}
    return {"tag": tag, "tokens": len(ids), "row": str(row), "input": str(out / "00-base.input.u16")}


def main(cases):
    tok = tokenizer()
    pairs = []
    for case in cases:
        entry = None
        for name in ("bench/bbeh-hard.json", "bench/bbeh23.json", "bench/bbeh23b.json"):
            path = ROOT / name
            if not path.is_file():
                continue
            found = next((item for item in json.loads(path.read_text(encoding="utf-8-sig"))["cases"]
                          if item["id"] == case), None)
            if found is not None:
                entry = found
                break
        if entry is None:
            pairs.append({"case": case, "error": "case not found in the benchmark files"})
            continue
        prompt = entry["input"] if isinstance(entry.get("input"), str) else entry["input"]["prompt"]
        plain = capture(tok, prompt, case + ":plain")
        checked = capture(tok, prompt + INSTRUCTION, case + ":checked")
        if "row" in plain and "row" in checked:
            pairs.append({"source": plain["row"], "donor": checked["row"], "case": case})
    report = {"pairs": pairs, "instruction_chars": len(INSTRUCTION)}
    out = ROOT / "trials" / "logic-fork" / "identical-pairs.json"
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps({"pairs": len(pairs), "report": str(out)}))
    return 0


if __name__ == "__main__":
    cases = sys.argv[1:] or ["word_sorting-0", "time_arithmetic-0", "web_of_lies-0", "boolean_expressions-0"]
    raise SystemExit(main(cases))
