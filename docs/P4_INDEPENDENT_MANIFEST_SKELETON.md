# P4 closed independent manifest — required skeleton (reviewer-produced; author does NOT fill answers)

Per V3 README schema `strata.p4-pool-metadata.v1`, the CLOSED independent manifest must carry verified provenance/composition/statuses (NOT just hashes). The Pi editor (author) does NOT receive answers; the independent reviewer issues only admission/hashes. Blind is NOT ready without this manifest.

## Top-level fields
- `schema`: strata.p4-pool-metadata.v1
- `frozen_gate_sha256`: 9c3d0e36… (behavior_receipt_gate; UNCHANGED — preflight rules are not gate modifications)
- `assessment_id`: digest
- `benchmark_source_sha256`: bbeh23.json = 8966a039… (166676 B); bbeh23b.json = d452cdec… (155743 B)
- `entries`: per-case list

## Per-entry fields
- `case_id` (e.g. bbeh23/example_family-0), `family`, `role` (primary/guard), `exposure` (unseen_attested for primary; V3 excludes editor-seen families {word_sorting,time_arithmetic,web_of_lies,boolean_expressions} from primary), `oracle` (unique_grader_verified when separately verified), `oracle_receipt_sha256` (EXTERNALLY verified commitment — a 64-hex digest alone is NOT evidence the receipt was checked), `order` (off_candidate/candidate_off).

## Statuses (preflight, not promotion gate)
- PASS_METADATA_ONLY: >=6 determinable, externally attested unseen, distinct primary across >=2 families + separate guard. Feasibility floor at zero losses; NOT power estimate, NOT independence proof, NOT runnable/capability result, NOT panel admission.
- FAIL: known contamination, role conflict, duplicate/invalid oracle, genuine verified insufficiency. Known exposed IDs denied even if manifest claims unseen.
- INFRA: provenance/normalization/solver-support/budget/oracle-eligibility/sealing missing. No raw cases or inference to paper over.

## Reviewer obligations (before redacted metadata)
Independently compare normalized semantics vs original prompt; verify official grading on the result inside authorized boundary; pin source + grader identities; attest unseen. Freeze/select independently; never choose cases using current candidate results. Keep real normalization/witnesses/answer-keys private to reviewer/scorer.