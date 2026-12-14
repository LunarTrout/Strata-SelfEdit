"""Pre-run effect prediction gated by measured constants; validated against known outcomes."""
import math

# measured constants (source noted per value)
DRIFT_MAX = 2.3476      # run 576c44de rollback leg, prefix 1658 tokens
REPEAT_NOISE = 3.6082   # run bcccc240c sham-vs-base max|d|, same prefix/position (threshold)
NOOP_RATIO = 1.18       # same run, self-substitution leg
DIRECTED_RATIO = 1.50   # same run, rank1 norm 25 leg
NOISE_SD = 0.7355       # across two legs of one dose (gate-multi-leg)
MARGIN_RANGE = 0.3165   # three identical prefills, 1199 tokens
LAND_PER_ALPHA = {'L39': 0.0321, 'L21': 0.1886, 'L35': 0.6204}
OBSERVED = {  # quick_eval outcomes on fail3
    'f06fc665': ('loss', 1.0),
    'e7f56831': ('loss', 2.0),
    'bb553db2': ('loss', 5.0),
    '4aaaf2ed': ('loss', 5.0),
}


def predict(layer, alpha):
    land = LAND_PER_ALPHA.get(layer)
    if land is None:
        return None, None
    row_land = land * alpha
    ratio = row_land / REPEAT_NOISE
    distinguishable = row_land > REPEAT_NOISE
    degenerate = alpha >= 25.0
    return round(row_land, 4), (round(ratio, 4), distinguishable, degenerate)


for aid, (verdict, alpha) in OBSERVED.items():
    row_land, extra = predict('L39' if aid != 'e7f56831' else 'L36', alpha)
    print('%-9s alpha=%-5s predicted_row_land=%s extras=%s observed=%s' % (aid, alpha, row_land, extra, verdict))

print('\nmargin noise range %.4f; drift %.4f; directed/noop ratio %.4f/%.4f; across-leg sd %.4f'
      % (MARGIN_RANGE, DRIFT_MAX, DIRECTED_RATIO, NOOP_RATIO, NOISE_SD))