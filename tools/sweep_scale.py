"""Scale sweep: what does *stronger* application of an entry do to the answer margin?

Each library entry is a rank-1 factored direction (outer product of left/right vectors).
`magnitude` is the only free scalar, so the same entry can be dialled up or down without
refitting.  This sweep applies every entry at several magnitudes on the failing prefix
and reads the next-token margin again, plus the donor trace as a control.

Keeps: entries whose gap_delta > 0 and donor_delta >= 0.  Writes the winning scaled
proposal to trials/projection/scaled/ so a generation-level pair test can arm it.
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from episode_harness import MCPClient  # noqa: E402

LIB = HERE / "trials/projection/library.json"
FAIL = "trials/projection/max_ex0.tokens"
DONOR = "trials/projection/donor_correct0.tokens"
LETTERS = ["E", "D"]
SCALES = [0.5, 1.0, 2.0, 4.0, 8.0]
SCALED = HERE / "trials/projection/scaled"


def margin(client, tokens_file):
    data = client.call("answer_margin", {"tokens_file": tokens_file, "letters": LETTERS})
    return {k: float(v) for k, v in (data.get("letter_logits") or {}).items()}


def gap(logits, target):
    other = [l for l in LETTERS if l != target][0]
    return logits.get(target, 0.0) - logits.get(other, 0.0)


def main():
    SCALED.mkdir(parents=True, exist_ok=True)
    entries = json.loads(LIB.read_text(encoding="utf-8"))["entries"]
    client = MCPClient(HERE / "server.py")
    client.initialize()

    base_fail, base_donor = margin(client, FAIL), margin(client, DONOR)
    print(f"base fail={base_fail} donor={base_donor}", flush=True)

    rows = []
    for entry in entries:
        spec = json.loads((HERE / entry["proposal"]).read_text(encoding="utf-8"))
        target = entry["target"]
        for scale in SCALES:
            variant = dict(spec, magnitude=float(spec["magnitude"]) * scale)
            name = f"{entry['name']}_x{scale:g}.proposal.json"
            path = SCALED / name
            path.write_text(json.dumps(variant), encoding="utf-8")
            rel = str(path.relative_to(HERE)).replace("\\", "/")
            client.call("apply_factored_live", {"proposal": rel, "layer": entry["layer"], "enable": True})
            try:
                fail, donor = margin(client, FAIL), margin(client, DONOR)
            finally:
                client.call("apply_factored_live", {"proposal": rel, "layer": entry["layer"], "enable": False})
            row = {"entry": entry["name"], "layer": entry["layer"], "scale": scale, "proposal": rel,
                   "gap": gap(fail, target), "gap_delta": gap(fail, target) - gap(base_fail, target),
                   "donor_gap_delta": gap(donor, target) - gap(base_donor, target),
                   "fail": fail, "donor": donor}
            rows.append(row)
            flag = "KEEP" if row["gap_delta"] > 0 and row["donor_gap_delta"] >= 0 else ""
            print(f"{entry['name']:10s} L{entry['layer']:<3d} x{scale:<4g} "
                  f"gap_d={row['gap_delta']:+.3f} donor_d={row['donor_gap_delta']:+.3f} {flag}", flush=True)

    keep = sorted([r for r in rows if r["gap_delta"] > 0 and r["donor_gap_delta"] >= 0],
                  key=lambda r: r["gap_delta"], reverse=True)
    out = HERE / "trials/harness/scale_sweep.json"
    out.write_text(json.dumps({"letters": LETTERS, "base_fail": base_fail, "base_donor": base_donor,
                               "rows": rows, "keep": keep, "ts": time.time()}, indent=1), encoding="utf-8")
    print(f"kept {len(keep)}/{len(rows)}")
    for r in keep[:5]:
        print(f"  best: {r['proposal']} gap_d={r['gap_delta']:+.3f} donor_d={r['donor_gap_delta']:+.3f}")
    print("->", out, flush=True)


if __name__ == "__main__":
    main()
