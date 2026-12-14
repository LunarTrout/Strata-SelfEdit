"""Thought-matrix compiler (spec 1.1): collapse transient patches into one token-independent update.

Mazzawi/Dherin et al. give M = (sum_i Wdelta_i a_i^T)(sum_i a_i a_i^T + rho I)^-1. Each captured pair
(source = state without the instruction, donor = state with it) contributes one transient patch
Wdelta_i = (y_donor - y_source) x_source^T / ||x_source||^2. The compiler solves for M in fp64 with ridge,
then keeps the top-r singular components as factored factors, optionally projected into the router
null-space and flagged for preserve_norm. This is the path that does not need thousands of pairs: the
regularised inverse pools evidence instead of averaging directions (lesson 360/361 showed averaging fails).
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import projection_tools as pt  # noqa: E402


def thought_matrix(pairs, input_format="fp16", ridge=1.0, rank=1, protect=None):
    xs, ys, xd, yd = [], [], [], []
    for pair in pairs:
        x_s, y_s = pt.snapshot(pair["source"], input_format)
        x_d, y_d = pt.snapshot(pair["donor"], input_format)
        xs.append(np.asarray(x_s, dtype=np.float64))
        ys.append(np.asarray(y_s, dtype=np.float64))
        xd.append(np.asarray(x_d, dtype=np.float64))
        yd.append(np.asarray(y_d, dtype=np.float64))
    X = np.stack(xs)
    Y = np.stack(ys)
    DY = np.stack(yd) - Y
    norms = np.linalg.norm(X, axis=1, keepdims=True) + 1e-12
    # Each patch is rank one: dY_i ~ DY_i x_i^T / ||x_i||^2. Pooling them with ridge is the thought matrix;
    # solving for W directly keeps the factor orientation the engine expects (out x in).
    G = X.T @ X + ridge * np.eye(X.shape[1])
    # X is (n, in) and DY is (n, out), so the normal equations give W^T; transpose to the engine's (out, in).
    W = np.linalg.solve(G, X.T @ DY).T
    residual = float(np.linalg.norm(X @ W.T - DY) / max(float(np.linalg.norm(DY)), 1e-12))
    u, s, vt = np.linalg.svd(W, full_matrices=False)
    # One factor per rank: a row of output_dim for the left side, a row of input_dim for the right.
    lefts = u[:, :rank].T.tolist()
    rights = vt[:rank].tolist()
    gains = [round(float(value), 6) for value in s[:rank]]
    result = {"pairs": len(pairs), "ridge": ridge, "rank": rank, "reconstruction_error": round(residual, 6),
              "singular_gains": gains, "lefts": lefts, "rights": rights}
    if protect:
        guards = [np.asarray(pt.snapshot(ref, input_format)[0], dtype=np.float64) for ref in protect]
        shifted = [float(np.linalg.norm(np.asarray(g, dtype=np.float64) @ W.T)) for g in guards]
        result["protected_shift_rms"] = round(float(np.sqrt(np.mean(np.square(shifted)))), 6)
    return result


def main():
    pairs_path = sys.argv[1] if len(sys.argv) > 1 else "trials/logic-fork/identical-pairs.json"
    pairs = json.loads((ROOT / pairs_path).read_text(encoding="utf-8-sig"))["pairs"]
    out = thought_matrix(pairs, ridge=1.0, rank=1)
    print(json.dumps({k: out[k] for k in ("pairs", "ridge", "rank", "reconstruction_error",
                                          "singular_gains", "protected_shift_rms") if k in out}))
    (ROOT / "trials" / "logic-fork" / "thought-matrix.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()