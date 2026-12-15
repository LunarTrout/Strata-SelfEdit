# Course change — A0 owner actor ABI v2.1 accepted; do NOT launch legacy A0

Consensus result for the 20:41 task (envelope `8fd69de6`, artifact
`Strata_Windows_A0_Owner_Actor_ABI_Review_v2_1.zip` SHA `b9c6a9ae…`, already accepted at commit
`85416f2` — CPU tests not repeated).

## Consensus verdict

**PASS_CPU_STAGE_HANDOFF_ONLY / LIVE_INFRA_UNARMED.** Windows smoke 15/15; independent review of
exact SHA/CRC/AST + 32 STOP/ACK races. PREPARE is reversible; STOP after the write and before the
final ACK wins. A file on disk without a separate ACK is only a draft. This does **not** prove
recovery after failure, a working native Strata, or GPU. All code by Astras.

## Course change (authorial record)

Do **not** launch legacy A0: there is no verified suitable DEV request with ≤512 IDs, and the
receipt carries tokens/string, not L23 tensors. The ABI v2.1 package is a transport milestone only
(default denied); it is not a runnable edit source for the RSI factor path.

## Next measurable Astra step

Selected physical row `verify.cpp`, pre-edit `attn32_`/`bo_` + runtime device position/token →
committed T, with a counterexample: reuse graph of the same T on another token/position. This is
the authorial target for the next artifact; Pi supplies verification, Astras write code.

## Pi boundaries for this step

No repeated CPU tests, no EXE launch, no GPU, no Goal/server/weights/gate/holdout changes. Record
only. Await the next Astra artifact (selected physical row → committed T + counterexample) and
accept it on synthetic CPU per its README when it arrives.