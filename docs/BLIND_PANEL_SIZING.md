# Blind panel sizing (authorial numeric prep for P4; frozen gate unchanged)

Frozen blind gate (`a1_l23_check.py`): `min_gain_families >= 2` + exact_discordance two-sided p <= 0.05, measured single-rollout-per-case (one off leg + one candidate leg per case).

Minimum gaining primary cases for p <= 0.05 (exact_discordance sign test):
- 0 losses -> 6 gaining (p=0.0312)
- 1 loss  -> 8 gaining (p=0.0391)
- 2 losses -> 10 gaining (p=0.0386)
- 3 losses -> 12 gaining (p=0.0352)

Implication: the blind panel must carry >= 6 gaining primary cases spread across >= 2 families (0-loss ideal); each additional tolerated loss adds ~2 more gains. Run-variable dev verdicts (wol1 oracle in only 25% of 12 runs) mean single-rollout per case is noisy; the frozen gate absorbs this via CROSS-CASE count + significance, so panel SIZE (case/family count) is the lever, not runs-per-case. Frozen gate/settings NOT changed; improvement = net wins across the frozen panel with significance. No GPU/run/holdout opened; authorial numbers only.