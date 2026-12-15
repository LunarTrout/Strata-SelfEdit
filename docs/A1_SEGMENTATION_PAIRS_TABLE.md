# Segmentation pairs/controls table (CPU-only) — `-!!` (A1) and `-><` (B2)

Per Vlad (267ee34/912da88): shared segmentation hypothesis but NOT one layer; do not rank GDN/QSA by raw L2 (sizes/scales differ); OFF/A/A = reproducibility, not donor spread; zero noise is not a divisor. Compare within-site deviations against matched benign controls; metric/rule pre-fixed. Result local (Pi/project), no external sending. No Goal/server/GPU.

## Independent oracle (machine-verified via checker OP defs)
| Token | Fold (primitives, RHS) | Oracle | Bad observation | Error type |
|---|---|---|---|---|
| `-!!` (A1) | [-4; `-`,`!`,`!`; RHS 3] | **7** | T21=4, T5=10 | under-segmentation (drops leading `-`) |
| `-><` (B2) | [-9; `-`,`><`; RHS 10] | **-9** (cross(-19,10)=-9<=0 -> a+b) | model splits atomic `><` into `>`+`<` | mis-segmentation of atomic primitive |

## Matched benign controls (same cut, similar context, NO segmentation error)
For each token: control = same-position fold of a correctly-segmented / non-compound op in similar context (e.g., single primitive with same RHS), producing no segmentation deviation. Controls establish the within-site benign spread. Bad and correct must be naturally produced captures of the declared parent (distinct request/resident/files).

## Alignment rules
- Same native prefix/position; cut immediately before the action commit (before serialization of the wrong state version); same chunk boundaries; same resident/runtime/parent.
- Controls matched on cut + context; no segmentation error in controls.

## Pre-fixed metric/rule (corrected)
- Per site S in {GDN ssm_out, QSA attn_output}: within-site deviation d_S = ||y_bad - y_correct||_S. Benign reference c_S = max pairwise ||y_ctrl_i - y_ctrl_j||_S among matched controls AT THE SAME SITE (each site's own scale; NO cross-site raw-L2 ranking).
- Prioritize S iff d_S > c_S (exceeds benign spread at that site).
- Outcome: both sites above control -> both prioritized (site open, causality needed); both not above -> site open; A1 vs B2 localize to different sites -> site open.
- One-sided signal only PRIORITIZES a site; causality is checked by matched ON/sham/rollback, not by this table.
- OFF/A/A establishes reproducibility only; zero noise is not a divisor — use benign control spread as the reference scale.

## Status
Table prepared (oracle machine-verified). Site choice remains OPEN until captures exist; GDN is hypothesis only. No layer/alpha chosen by final number.