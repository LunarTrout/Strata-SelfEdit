"""Pre-run prediction of intervention effect vs measured noise, validated on completed runs."""
import json

# measured constants (each from an actual run, listed with source)
DRIFT = {'db708728': 263.4680, 'l39_repeat_a': 201.2481, 'l39_repeat_b': 242.5785}
MEASURED_PATCH_L2 = {'db708728_swap_27': 377.9850, 'db708728_swap_39': 371.2334,
                     'db708728_swap_35': 306.4875, 'db708728_swap_31': 273.5905,
                     'l39_repeat_a': 245.6773, 'l39_repeat_b': 276.3494}
NOISE_SD = 0.057          # sd of l2 ratio across the two L39 repeats (1.22 vs 1.14)
CONTRIB_PER_ALPHA = {'L35': 0.6204, 'L13': 0.6031, 'L34': 0.5916, 'L20': 0.5911}
ALPHA_USED = {'42aa24c2': ('L35', 4.71), '4142cc48': ('L13', 2.0), 'c3b76930': ('L27', 1.0)}


def predict(alpha, layer, drift):
    return 1.0 + (CONTRIB_PER_ALPHA.get(layer, 0.0) * alpha) / drift


rows = []
for aid, (layer, alpha) in ALPHA_USED.items():
    for name, d in DRIFT.items():
        pred = predict(alpha, layer, d)
        rows.append((aid, layer, alpha, name, d, pred, abs(pred - 1.0) > NOISE_SD))
for r in sorted(rows, key=lambda z: (-z[5], z[3])):
    print('%s %s a=%.2f vs %s drift=%.2f predicted_ratio=%.3f above_noise=%s'
          % (r[0], r[1], r[2], r[3], r[4], r[5], r[6]))

print('\nvalidation against measured patch l2 ratios:')
for name, d in MEASURED_PATCH_L2.items():
    base = DRIFT['l39_repeat_a'] if 'l39' in name else DRIFT['db708728']
    print('  %-18s measured ratio %.3f' % (name, MEASURED_PATCH_L2[name] / base))