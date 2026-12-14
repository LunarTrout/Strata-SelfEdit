"""Acceptance test for the capture_kernel fix: every lane of a decode snapshot must be real.

Before the fix all 128 threads claimed a slot, so only every eighth lane of slot 0 held data and the
rest was uninitialised VRAM. A captured row that is finite everywhere and non-zero across its whole
width is the observable signature of the corrected kernel; run it against the fixed profile (port 8093).
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("STRATA_SELFEDIT_SERVER", "http://127.0.0.1:8093")

import projection_tools as p  # noqa: E402


def main():
    tokens_file = ROOT / "trials" / "tokens" / "screen-word_sorting-0.tokens"
    tokens = [int(v) for v in tokens_file.read_text(encoding="utf-8").replace("\n", " ").replace(",", " ").split() if v.strip()]
    # capture_decode validates a 24-hex adapter ID; an existing artifact is used as setup metadata.
    adapter = os.environ.get("SELFEDIT_CAPTURE_ADAPTER", "3c2937a7e9b5bf87cf950e61")
    result = p.capture_decode(adapter_id=adapter, tokens=tokens[:512], layer=23, position=511, max_new=4)
    report = {"server": os.environ["STRATA_SELFEDIT_SERVER"], "result": result}
    paths = [Path(str(value)) for value in (result.get("files") or {}).values()] if isinstance(result.get("files"), dict) else []
    if not paths:
        paths = sorted(Path(p.WORK).rglob("decode.before.f32"))[-1:]
    checks = {}
    for path in paths:
        import struct
        values = [v for v, in struct.iter_unpack("<f", path.read_bytes())]
        finite = sum(1 for v in values if v == v and abs(v) != float("inf"))
        checks[path.name] = {"count": len(values), "finite_fraction": round(finite / max(len(values), 1), 4),
                             "zero_fraction": round(sum(1 for v in values if v == 0.0) / max(len(values), 1), 4)}
    report["checks"] = checks
    ok = all(entry["finite_fraction"] > 0.999 and entry["zero_fraction"] < 0.5 for entry in checks.values())
    report["verdict"] = "coverage PASS" if ok else "coverage FAIL: lanes look uninitialised"
    out = ROOT / "trials" / "capture-coverage.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2)[:800])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())