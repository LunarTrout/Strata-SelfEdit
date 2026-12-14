"""Capture one projection row per real prompt so contrast statistics have enough rows.

Short synthetic prompts never reach the QSA prefill path, so every file here is a real benchmark input.
Each capture runs a single arm (base) on the resident engine and records the row paths for later fitting.
"""
import json
import pathlib
import subprocess
import sys
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
PY = sys.executable
SERVER = "http://127.0.0.1:8083"
ADAPTER = "3c2937a7e9b5bf87cf950e61"
LAYER = 23


def capture(name, limit=512):
    source = ROOT / "trials" / "tokens" / (name + ".tokens")
    if not source.is_file():
        return {"name": name, "error": "missing token file"}
    ids = [int(v) for v in source.read_text(encoding="utf-8").replace("\n", " ").replace(",", " ").split() if v.strip()][:limit]
    if len(ids) < 8:
        return {"name": name, "error": "prompt too short for the prefill path"}
    parent = ROOT / "trials" / "projection" / uuid.uuid4().hex
    parent.mkdir(parents=True)
    (parent / "prompt.tokens").write_text(",".join(map(str, ids)), encoding="ascii")
    out = parent / "output"
    command = [PY, str(ROOT / "probe-paired.py"), ADAPTER, str(parent / "prompt.tokens"),
               "--hot-server", SERVER, "--cases", "base", "--max-new", "1",
               "--projection-layer", str(LAYER), "--projection-position", str(len(ids) - 2),
               "--projection-operation", "qsa_output", "--out", str(out)]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    row = out / f"00-base.before.f32"
    if not row.is_file():
        return {"name": name, "error": (done.stderr or "")[-200:]}
    return {"name": name, "tokens": len(ids), "row": str(row), "input": str(out / "00-base.input.u16")}


def main(names):
    rows = [capture(name) for name in names]
    good = [row for row in rows if "row" in row]
    report = {"captured": len(good), "of": len(rows), "rows": rows}
    out = ROOT / "trials" / "logic-fork" / f"rows-{len(good)}.json"
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps({"captured": len(good), "of": len(rows), "report": str(out)}))
    return 0


if __name__ == "__main__":
    names = sys.argv[1:] or ["pair320-fail", "pair320-pass", "screen-word_sorting-0", "screen-word_sorting-1",
                             "screen-time_arithmetic-0", "screen-time_arithmetic-1", "screen-web_of_lies-0",
                             "screen-web_of_lies-1", "screen-boolean_expressions-0"]
    raise SystemExit(main(names))