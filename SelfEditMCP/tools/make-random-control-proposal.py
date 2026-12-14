"""Equal-magnitude random control proposal with the same factor norms as a real one."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import numpy as np


def main():
    ref_path, out_path, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    with open(ref_path, "r", encoding="utf-8-sig") as f:
        ref = json.load(f)
    rng = np.random.default_rng(seed)
    lefts, rights = [], []
    for i in range(ref.get("rank", 1)):
        ln = float(np.linalg.norm(ref["lefts"][i])) if "lefts" in ref else float(np.linalg.norm(ref["left"]))
        rn = float(np.linalg.norm(ref["rights"][i])) if "rights" in ref else float(np.linalg.norm(ref["right"]))
        dim_l = len(ref["left"]) if "left" in ref else len(ref["lefts"][0])
        dim_r = len(ref["right"]) if "right" in ref else len(ref["rights"][0])
        lv = rng.standard_normal(dim_l)
        rv = rng.standard_normal(dim_r)
        lefts.append((lv / np.linalg.norm(lv) * ln).tolist())
        rights.append((rv / np.linalg.norm(rv) * rn).tolist())
    prop = {"kind": "rank_r_cpu_proposal", "rank": len(lefts), "lefts": lefts, "rights": rights,
            "fit_relative_error": None, "protected_shift_rms": 0.0, "relative_target_energy": 1.0,
            "left": lefts[0], "right": rights[0]}
    with open(out_path if os.path.isabs(out_path) else os.path.join(ROOT, out_path), "w", encoding="utf-8") as f:
        json.dump(prop, f)
    print(json.dumps({"out": os.path.basename(out_path), "rank": len(lefts),
                      "l2_left": round(float(np.linalg.norm(lefts[0])), 6),
                      "l2_right": round(float(np.linalg.norm(rights[0])), 6)}, sort_keys=True))


if __name__ == "__main__":
    main()