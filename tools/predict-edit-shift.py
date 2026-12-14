"""Predict the residual-stream shift an edit causes, from its factor norms and a captured input row."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(p):
    with open(os.path.join(ROOT, p) if not os.path.isabs(p) else p, "r", encoding="utf-8-sig") as f:
        return json.load(f)

def load_input(p):
    path = os.path.join(ROOT, p) if not os.path.isabs(p) else p
    import numpy as np
    data = np.fromfile(path, dtype=np.float16)
    return [float(v) for v in data]

def main():
    prop = load(sys.argv[1])
    inp = load_input(sys.argv[2])
    if "left" in prop:
        lefts, rights = [prop["left"]], [prop.get("right") or prop["left"]]
    else:
        lefts, rights = prop["lefts"], prop["rights"]
    shift_total = 0.0
    for l_vec, r_vec in zip(lefts, rights):
        ln_i = sum(v * v for v in l_vec) ** 0.5
        rn_i = sum(v * v for v in r_vec) ** 0.5
        assert len(r_vec) == len(inp), (len(r_vec), len(inp))
        dot_i = sum(a * b for a, b in zip(r_vec, inp))
        shift_total += abs(dot_i) * ln_i
    print(json.dumps({"rank": prop.get("rank"), "terms": len(lefts),
                      "predicted_shift_l2_unit_alpha": round(shift_total, 6)}, sort_keys=True))
    return
    left = prop["left"]
    right = prop.get("right") or left
    ln = sum(v * v for v in left) ** 0.5
    rn = sum(v * v for v in right) ** 0.5
    assert len(right) == len(inp), (len(right), len(inp))
    dot = sum(a * b for a, b in zip(right, inp))
    out = {"l2_left": round(ln, 6), "l2_right": round(rn, 6), "input_l2": round(sum(v * v for v in inp) ** 0.5, 6),
           "right_dot_input": round(dot, 6), "predicted_shift_l2_unit_alpha": round(abs(dot) * ln, 6),
           "fit_relative_error": prop.get("fit_relative_error"), "rank": prop.get("rank")}
    print(json.dumps(out, sort_keys=True))

if __name__ == "__main__":
    main()