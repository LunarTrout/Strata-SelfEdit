# Existing L23 projection artifacts (offline lead, no new GPU)

Found in `trials/projection/` (pre-existing, from earlier runs):
- `_l23_out.json`: single 2048-dim L23 output activation vector.
- `l23-rank1.tensor.json`: rank-1 proposal — kind/rank=1, left(2048)=output dir, right(4096)=input dir, tensor=`blk.23.attn_output.weight`; fit_relative_error=0.668 (POOR), protected_shift_rms=0.050, relative_target_energy=0.608.
- `l23-three.tensor.json`, `b7e73f6e-l23-bound.json`, `control-s7-l23-bound.json`, `negate-b7e73f6e-l23-bound.json`, `sweep2-23-{0.05,0.1,0.25}.proposal.json`: further L23 rank/alpha artifacts.
- `wolnative-web_of_lies-0-r/s`, `boolnat-web_of_lies-0-r/s`, `wol-web_of_lies-0-r/s`: web_of_lies-0 capture dirs.

Assessment: these are existing data (no GPU call needed to read). The rank-1 proposal's fit_relative_error=0.668 is poor and its provenance (exact L23/attn_output/width/phase/position/ring-generation + matched PASS/FAIL pair) is UNVERIFIED — per Vlad, donor data requires a positive native reader receipt. So NOT directly usable as the donor direction yet.

Next step: Astra's live reader receipt must verify provenance for a matched PASS/FAIL pair among these (or a fresh capture). If a valid pair exists, derive u offline via `tools/derive_donor_u.py` (no new GPU) → author rank-1 L23 edit. This is the cheapest potential offline unblock of N5.

## Strongest candidate: b7e73f6e-l23-bound
- `b7e73f6e-l23-bound.json` (+ base `b7e73f6ef6b74765b40afc78136161b3.proposal.json`): kind=rank_r_cpu_proposal, rank=1, tensor=`blk.23.attn_output.weight`, **fit_relative_error=0.0099 (excellent)**, relative_target_energy=1.0; matched control `control-s7-l23-bound.json` (protected_shift_rms=0.0) and `negate-b7e73f6e-l23-bound.json`.
- Unlike `l23-rank1.tensor.json` (fit 0.668, poor), this reconstructs its target well.
- Provenance NOT in-file and NOT recoverable offline (no b7e73f6e link in manifests/harness/base-cache). So it is a strong direction candidate pending Astra's reader receipt confirming exact L23/attn_output/width/phase/position/ring-generation + the contrast it encodes. If verified, it is the cheapest offline path to a rank-1 L23 edit (no new GPU).
- Structural assessment (`tools/assess_b7e73f6e.py`, CPU): left_dim=2048, right_dim=4096 (correct attn_output geometry); ||left||=1.0000 (unit output direction), ||right||=0.2113; DENSE (all 2048 entries nonzero, top-10 energy frac=0.061, top-50=0.192); fit=0.0099, target_energy=1.0. => structurally viable rank-1 direction (unit-norm, excellent fit), dense rather than sparse; only provenance remains.