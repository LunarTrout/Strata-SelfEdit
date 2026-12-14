"""Pre-run gate for a fit proposal: reconstruction error, protected shift, predicted noise ratio."""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIT_ERR_MAX = 0.05          # within-case sham fit measured 0.0099; cross-case 0.8199 -> reject
PROTECTED_MAX = 0.0         # any protected-row movement is harm surface
NOISE_L23 = 3.646370        # measured per-site sham noise (trials/evolution/site-noise-table.json)
PREDICTED_MAX = NOISE_L23   # both polarities at Frobenius 0.0106 broke base-pass cases; treat above-noise shift as generic harm risk

def load(p):
    with open(p if os.path.isabs(p) else os.path.join(ROOT, p), "r", encoding="utf-8-sig") as f:
        return json.load(f)

def main():
    prop_path, input_path = sys.argv[1], sys.argv[2]
    prop = load(prop_path)
    out = subprocess.run([sys.executable, "-X", "utf8", os.path.join(ROOT, "tools/predict-edit-shift.py"),
                          prop_path, input_path], capture_output=True, text=True).stdout.strip()
    pred = json.loads(out) if out else {}
    shift = pred.get("predicted_shift_l2_unit_alpha", 0.0)
    err = prop.get("fit_relative_error")
    prot = prop.get("protected_shift_rms") or 0.0
    reasons = []
    if not isinstance(err, (int, float)) or err > FIT_ERR_MAX:
        err_txt = "none" if not isinstance(err, (int, float)) else "%.6f" % err
        reasons.append("FIT_ERR %s > %.3f" % (err_txt, FIT_ERR_MAX))
    if prot > PROTECTED_MAX:
        reasons.append("PROTECTED_SHIFT %.6f > %.1f" % (prot, PROTECTED_MAX))
    if shift > PREDICTED_MAX:
        reasons.append("GENERIC_HARM_RISK predicted_shift %.4f > noise %.4f" % (shift, PREDICTED_MAX))
    verdict = "REJECT" if reasons else "PROMISING_NEEDS_SIGN_AND_CONTROL"
    print(json.dumps({"proposal": os.path.basename(prop_path)[:12], "fit_relative_error": err,
                      "protected_shift_rms": prot, "predicted_shift_l2": shift,
                      "verdict": verdict, "reasons": reasons}, sort_keys=True))

if __name__ == "__main__":
    main()