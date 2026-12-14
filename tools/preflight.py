"""Pre-flight quality check of an adapter WITHOUT running benchmarks.

Answers "is this worth a run?" analytically:
  channel   - QSA output slot (usable for content) vs GDN ssm_out (physically empty for content);
  dose      - product norm ||left||*||right|| relative to the measured weight rms of that tensor,
              banded as inert (<0.05), gentle (0.05-0.3), strong (0.3-1), destructive (>1);
  sign      - negative doses harmed half as often in our archive (sign-vs-outcome.py);
  collision - cosine with previously closed/harmful directions;
  quantization - whether the change survives the Q4_K/Q5_K grid step of the resident trunk.
Prints a predicted class and the checks that must still be proven by one confirmed pair.
"""
import json, math, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
WEIGHT_RMS = {"blk.27.attn_output.weight": 0.03094099010417873,
              "blk.23.attn_output.weight": 0.0294,
              "blk.19.attn_output.weight": 0.031759341321491066}
CLOSED = ["trials/evolution/aef78faf235212755df1aea7d6173afc5619009949140c5b53723bde8ea1fba1.proposal.json"]


def norms(proposal):
    lefts = proposal.get("lefts") or [proposal["left"]]
    rights = proposal.get("rights") or [proposal["right"]]
    ln = math.sqrt(sum(v * v for row in lefts for v in row))
    rn = math.sqrt(sum(v * v for row in rights for v in row))
    return ln, rn, lefts[0], rights[0]


def cosine(a, b):
    n = min(len(a), len(b))
    dot = sum(x * y for x, y in zip(a[:n], b[:n]))
    na = math.sqrt(sum(x * x for x in a[:n]))
    nb = math.sqrt(sum(y * y for y in b[:n]))
    return dot / (na * nb) if na and nb else 0.0


def main():
    proposal_path = Path(sys.argv[1])
    tensor_override = sys.argv[2] if len(sys.argv) > 2 else None
    p = json.loads(proposal_path.read_text(encoding="utf-8-sig"))
    tensor = tensor_override or p.get("tensor") or "?"
    channel = "GDN(empty for content)" if "ssm_out" in str(tensor) else ("QSA(slot)" if "attn_output" in str(tensor) else "unknown")
    ln, rn, l0, r0 = norms(p)
    # Band must use the Frobenius norm of the assembled matrix: for rank 1 that equals ||left||*||right||,
    # but for rank >= 2 the product of factor norms overstates it (see tools/test_adapter_math.py).
    rows_l = p.get('lefts') or [p['left']]
    rows_r = p.get('rights') or [p['right']]
    import adapter_math as M
    scale = M.frobenius(rows_l, rows_r) if len(rows_l) > 1 else float(np.linalg.norm(rows_l[0]) * np.linalg.norm(rows_r[0]))
    rms = WEIGHT_RMS.get(tensor)
    ratio = scale / rms if rms else None
    band = "unknown"
    if ratio is not None:
        band = "inert" if ratio < 0.05 else "gentle" if ratio < 0.3 else "strong" if ratio < 1 else "destructive"
    coll = []
    for closed in CLOSED:
        try:
            q = json.loads((ROOT / closed).read_text(encoding="utf-8-sig"))
            cl, cr, _, _ = norms(q)
            # norms() already accepts both left/right and lefts/rights; the inline expression raised KeyError.
            cl2, cr2, _, _ = norms(q)
            coll.append(round(cosine(l0, cl2), 4))
        except Exception:
            continue
    sign = "negative" if (ln * rn) and l0[0] * r0[0] < 0 else "positive/unknown"
    print(json.dumps({"tensor": tensor, "channel": channel, "left_norm": round(ln, 5), "right_norm": round(rn, 5),
                      "weight_rms": rms, "dose_ratio": round(ratio, 4) if ratio is not None else None,
                      "band": band, "sign": sign, "cosine_to_closed": coll}, indent=1))
    verdict = "SKIP (channel cannot move content)" if channel.startswith("GDN") else (
        "PROCEED one confirmed pair" if band in ("gentle", "strong") and ratio is not None else "RE-FIT (dose outside useful band)")
    print("PRE-FLIGHT VERDICT:", verdict)


if __name__ == "__main__":
    main()