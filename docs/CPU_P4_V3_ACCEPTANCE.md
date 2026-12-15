# CPU P4 v3 acceptance (synthetic CPU tests only; replaces P4 part of v2)

Package: `Strata_P4_CPU_Oracles_and_Blind_Preflight_v3.zip`, SHA-256 `71e9cf3f092333a7b943327c1dc5af6aa80d312aa0af2680a27dd80b7bb5a4f9` VERIFIED match, size 23388 B. Extracted to disposable `Strata_P4_v3_accept_staging`. Ran ONLY synthetic CPU acceptance per README; code NOT changed.

## Tests — all PASS
- `unittest discover` **47 OK**: arithmetic (bounds/domain-parse-fail-closed/fraction-explicit-ops/negative-floor-sign/no-exact-result-when-limit/user-symbols-no-intrinsic-meaning + consensus domain/exact-negatives/cross-multiplication/limits-not-answer/operator-requires-semantics); object_count (absence-only-if-complete/exact-disjoint-sum/reject-duplicates/reject-inexact/reject-unknown-units + consensus dependency-scope/equal-totals-dont-resolve-category/exhaustiveness-required/explicit-category-no-grader-key/id-duplicate/invalid-types/random-permutation/units-fail-closed); temporal_schedule (200-reference-inventories/aggregate-cap-before-sorting/count-distinct-starts/half-open-no-overlap/merge-end-not-on-grid/projected-invariance-actual-ambiguity/unknown-not-failure-schema); panel 16 incl `test_seen_family_excluded_from_primary` + arithmetic/temporal/object_counting/exposed/later-exposed exposure-never-credit.
- `independent_witness.py` PASS (determinacy/projected ambiguity/UNSAT/cap/definition-order/sign-test bounds).
- `consensus_differential.py` PASS (164 synthetic WOL systems, 4 Dyck controls).
- SHA256SUMS **15/15 verified, 0 mismatches**.

## V3 stricter preselection
Editor-seen families EXCLUDED from primary eligibility (`test_seen_family_excluded_from_primary`); protected guard separate. Aligns with the finding that web_of_lies family is editor-seen (bbeh-hard) -> not primary-eligible. These are preflight eligibility rules, NOT modifications to the frozen promotion gate.

## Constraints honored
Code not changed; real blind cases NOT opened, answers NOT requested; `PASS_METADATA_ONLY` is NOT panel admission; capture from previous archive NOT replaced; GPU/EXE/server/Goal/weights/holdout/gate untouched; no launch.

## Verdict
CPU ACCEPTANCE PASS on synthetic tests. NOT panel clearance, NOT independence proof, NOT runnable/capability result, NOT A1. Blind panel requires a CLOSED independent manifest with verified provenance, composition and statuses — not just hashes. Frozen gate unchanged.