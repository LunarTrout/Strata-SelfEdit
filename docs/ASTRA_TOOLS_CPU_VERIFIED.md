# Astra tools — independent CPU verification (this session)

All four engineering tools independently CPU-verified (CUDA_VISIBLE_DEVICES=-1, no GPU/live):
- Factored compiler `l23_compile.py`: 9 unittest OK (incl projector-cannot-be-substituted, negative_controls, rank4 roundtrip).
- Exact L23 QSA OFF-capture: verify-offline.log `EXACT_L23_QSA_OFF_CPU_CONTRACT_OK checks=33` (Astra witness; compile_verified_unregistered_not_live).
- Native exact-factor smoke decoder `verify_smoke`: 3 unittest OK (on/off ranks 0/1/4; rejects wrong exit/scope/mismatch/pin).
- Fast-Screen `fast_screen.py` (conditional-logprob): 18 unittest OK (needs a1_l23_check on PYTHONPATH). Key: refuses re-tokenized prefix + improper prefix without exact ending + wrong conditioning token => aligns with "no local-tokenizer substitution"; requires proven request-bound native logits (not an offline unblock).

Conclusion: the full offline toolchain is verified. None emits a receipt or runs live; the sole remaining node for a working edit is the external native-provenance prefix + owner-approved GPU capture. No GPU/server/weights/holdout/registration/Goal touched; 87MB smoke EXE not run.