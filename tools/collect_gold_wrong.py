"""Contrast rows for gold-vs-wrong: same prompt, continuation is the gold answer vs the wrong one.

Each pair captures the L23 QSA row after (prompt + continuation prefix) so the delta isolates the state
that accompanies a correct versus an incorrect answer, not two different prompts.
"""
import json, os, pathlib, subprocess, sys, uuid
ROOT = pathlib.Path(__file__).resolve().parents[1]
PY = sys.executable
SERVER = "http://127.0.0.1:8083"
LAYER = int(__import__("os").environ.get("GW_LAYER", "23"))
ADAPTER = "3c2937a7e9b5bf87cf950e61"  # probe-paired requires a real adapter id; the base arm is captured regardless

def capture(ids, tag, position=None):
    parent = ROOT / "trials" / "projection" / uuid.uuid4().hex
    parent.mkdir(parents=True)
    (parent / "prompt.tokens").write_text(",".join(map(str, ids)), encoding="ascii")
    out = parent / "output"
    cmd = [PY, str(ROOT / "probe-paired.py"), ADAPTER, str(parent / "prompt.tokens"),
           "--hot-server", SERVER, "--cases", "base", "--max-new", "1",
           "--projection-layer", str(LAYER), "--projection-position", str(position if position is not None else len(ids) - 2),
           "--projection-operation", "qsa_output", "--out", str(out)]
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    row = out / "00-base.before.f32"
    if not row.is_file():
        return {"tag": tag, "error": (done.stderr or "")[-200:]}
    return {"tag": tag, "row": str(row), "input": str(out / "00-base.input.u16"), "tokens": len(ids)}

def main(triples):
    sys.path.insert(0, str(ROOT)); from tools.mk_tokens import load_tokenizer
    tok = load_tokenizer()
    bench = json.loads((ROOT / "bench/bbeh-hard.json").read_text(encoding="utf-8-sig"))
    cases = {c["id"]: c for c in bench["cases"]}
    pairs = []
    for cid, wrong in triples:
        entry = cases[cid]
        prompt = entry["input"] if isinstance(entry.get("input"), str) else entry["input"]["prompt"]
        gold = str(entry["target"])
        base_ids = tok.encode(prompt)[:400]
        offsets = [int(v) for v in os.environ.get("GW_POSITIONS", "").split(",") if v.strip()] or [1]
        positions = [len(base_ids) + off for off in offsets]
        for off, pos in zip(offsets, positions):
            src = capture(base_ids + tok.encode("\n" + wrong), f"{cid}-wrong@off{off}", position=pos)
            don = capture(base_ids + tok.encode("\n" + gold), f"{cid}-gold@off{off}", position=pos)
            if "error" in src or "error" in don:
                print(json.dumps({"case": cid, "off": off, "error": (src.get("error") or don.get("error"))[:80]}))
                continue
            pairs.append({"case": cid, "offset": off, "position": pos, "source": src["row"], "donor": don["row"],
                          "source_input": src["input"], "donor_input": don["input"]})
            print(json.dumps({"case": cid, "off": off, "pos": pos, "ok": True}))
    out = ROOT / "trials/logic-fork/gold-wrong-pairs-l39.json"
    out.write_text(json.dumps({"pairs": pairs}, indent=1), encoding="utf-8")
    print(json.dumps({"pairs": len(pairs), "report": str(out)}))

if __name__ == "__main__":
    import os
triples = json.loads(os.environ["GW_TRIPLES"]) if os.environ.get("GW_TRIPLES") else [("boolean_expressions-0", "(B)"), ("time_arithmetic-0", "[Lily, Emma]"), ("web_of_lies-0", "yes, no, no")]
main(triples)
