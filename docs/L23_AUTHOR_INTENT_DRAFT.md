# L23 author intent DRAFT (prepared offline; direction/alpha pending valid origin for y)

schema: strata.l23.author-intent.v1 | parent: off | site: blk.23.attn_output.weight (in 4096, out 2048; rank by loaded profile before admission).

## Prepared from real data (CPU tools, no GPU)
- case identifiers (l23_author_intent.py case-id --suite bench/bbeh-hard.json):
  - target: bbeh-hard/web_of_lies-1, case_sha256 76ef35e7360949b74a9a3bcb72a46b881bdda2bd9d4e1ee00e415fc622e6111a
  - guard:  bbeh-hard/web_of_lies-0, case_sha256 83e7a6de19e638efdf16f2dece3fe154ec8b57da4216c81daa8f81bb45316a80
  (namespace-qualified source; short IDs not unique across suite — digest match mandatory.)
- expected_pins.model_sha256 = trunk 8443EBA86DA6875F71AA6CFCE258F57292F3CD89EB5FC9F57A535DB86C42A0B7.
  engine/tokenizer/grader sha256: to be pinned from the admitted runtime before lint (intent fixation only; lint does not attest runtime/tokenizer/grader/origin).

## Hypothesis (narrow, rejectable)
Multi-hop truth-value propagation through nested cardinality statements ("exactly one of {...}") is the failure mode in web_of_lies; a rank-1 L23 attn_output edit that strengthens this propagation should raise resolution on held-out web_of_lies cases WITHOUT breaking cases where the correct answer is genuinely ambiguous/unknown. Protection: guard web_of_lies-0 (clean yes/no) must not regress; do not forbid unknown globally.

## Dev-entry tokens (CPU tokenizer, round-trip verified)
strata_tokenizer.py Tokenizer(vocab.json+merges.txt+token_type.json, pre=qwen35); decode(encode(s))==s OK:
- target_tokens (correct first differing word "no") = [2083]
- alt_tokens (wrong first differing word "yes") = [9405]
(web_of_lies-1: ref `no,yes,no` vs trace 2d90f4c7 `<yes,yes,no>`; first differing token.) These are answer-word encodes; EXACT in-context native IDs (chat template + prefix) still require the native render of the trace.

## PENDING (blocks a complete intent)
- direction=[[index,coefficient],...] and alpha in [-0.25,1]: require a VALID origin for y (provenanced L23 activations for the PASS/FAIL pair). Current CAA captures INVALID_SITE_PROVENANCE; cannot invent coordinate without observation. => BLOCKED on this field until Astra's live reader receipt.
- dev prefix_tokens: exact native IDs of common prefix before divergence (full prompt+reasoning render); plus exact in-context target/alt token IDs (not just raw word encodes).

## Next when unblocked
Fill direction/alpha + tokens -> `python l23_author_intent.py lint intent.json --suite bench/bbeh-hard.json` -> preview (NOT admission). Effect claim only after independent fresh A0/A1 comparison at one actual budget + regression veto. No GPU/register/launch; Goal/weights/server/leader/holdout untouched.