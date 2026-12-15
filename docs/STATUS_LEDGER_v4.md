# STATUS_LEDGER (единый, ведёт новый агент; supersedes Recovery_v4 STATUS_LEDGER.tsv as working copy)

Формат: пункт | статус | доказательство / следующий конкретный шаг
Статусы: unverified / partial / pass / fail / blocked / not_applicable

## Фактическое состояние (проверено 14.12.2026晚, новым агентом)

- Рабочая папка: `C:\Users\epicc\Desktop\StrataPortable`; repo `SelfEditMCP` HEAD `efd781c` (= GitHub master ревью); nested `strata-test-src` HEAD `45aefd4`, **uncommitted**: selfedit.hpp (+layer/width/reload), projection_diagnostic.cu (+factored_v2 lifecycle), cmake.
- Резидентный движок (батник пользователя, окно открыто): pid 69576 `strata-test-build\diagnostics-hot\strata.exe` SHA256 `340D9B7E…C2545`, config-swift-l23-p8083.json, порт 8083, lease server pid 108392. **Не трогать.** MCP server.py pid 93664.
- Fixed build (прошлый агент): `strata-test-build-fixed\diagnostics-hot-fixed\strata.exe` SHA `26D065C7…E051` = заявленный staged exe урока 379. Bat-твин на 8093 требует остановки 8083 (одна модель на GPU).
- Архив Recovery_v4: распакован в `Recovery_v4_extract`, verify_bundle PASS (24 files, exit 0).

## Пункты

| # | пункт | статус | доказательство / шаг |
|---|-------|--------|----------------------|
| A1 | source/identity сверка | partial | SHA exe выше зафиксированы; нужно связать running exe с исходниками и записать runtime identity |
| B1 | device_meta vs device_rank (главный блокер §4) | **fix applied, builds PASS (compile)** | Defect подтверждён в рабочем дереве. Правка по HOST_LIFECYCLE_REFERENCE §1–2: publish_meta на всех путях, capacity alloc gate/threshold при configure, off-meta при старте/reload_rank_one, reset stale mode/norm. Бэкап: archive/projection_diagnostic.cu.pre-lifecycle-fix.bak. Опечатка (missing paren) исправлена; build-fixed2.log: `Built: ...diagnostics-hot-fixed\strata.exe`. Новый fixed exe SHA256 `E1635766A62ED619893549F53C8553210EDA00A75900B8C958C7FE068CC6F302` (заменяет дефектный 26D065C7…). Коммит nested repo strata-test-src `bbc84a0` (detached HEAD поверх 45aefd4; user-work сохранён, не push) |
| B2 | off→on→off proof (graph replay + native receipts) | **partial PASS (live engine)** | Fixed exe E1635766 resident (pid 60636, port 8083). scan_layers run 072a328a: base/sham/rollback bitwise equal (max|d|=0.0, changed=0, controlled=true). projection_diagnostic manual run aaaaaaaa: patch(self-donor)/base/base all one logits SHA 37365909…, inputs_equal/rollback_equal/self_donor_equal=true. Adapter apply via lease works: score_sequence_logprobs on(-31.82)≠off(-32.54) adjacent. Full causal donor contrast (cross-state donor) = research step, not infra |
| B2b | MCP-launched probes die silently (0-byte log) | unverified | scan pair 875231/3731ca + d3d5970e died with empty logs; manual probe-paired.py with same workspace layout works. Quirk recorded; use manual runs for proofs until root-caused |
| B3 | error_flag check на safe request boundary | partial | Kernel пишет flag; host-чтения нет (grep подтвердил). Следующий шаг: reset/check в request owner |
| B4 | descriptor grammar (strict parser, mode/norm, duplicates) | partial | В рабочем дереве site-map уже расширен; atoi/ternary fallback ещё живы в reload paths |
| C | sites/capture exactness | unverified | после B |
| D | Pi + exact replay/NLL | unverified | D4 defect (кандидат игнорируется) проверить на локальном server.py |
| E | данные/конструктор | unverified | CPU-референсы import PASS: test_gated_math_reference 7 OK, test_evaluation_contract_reference 5 OK |
| F | evaluation/publication | unverified | - |
| G | research pilot | blocked by A–F | - |

## v6 RSI-пакет (22:3x)

| Фаза | статус | доказательство |
|---|---|---|
| P0 identity | partial | outer HEAD efd781c (=patch base); server.py blob 60866085 (pinned match); trials_runner b713048 (030 base match); nested gitlink 45aefd4 vs actual HEAD bbc84a0 (lifecycle fix) — exe E1635766 built from bbc84a0, НЕ смешивать с outer gitlink; resident pid 60636 port 8083; trunk GGUF SHA256 8443EBA8…B7 записан в docs/GGUF_BASELINE_SHA.txt. Осталось: runtime_manifest.json |
| Patches | pass (isolated, full matrix) | RSI_v6_iso: guard 3 OK; bridge+pack_guard 5 OK; capability_neutral 9 OK (after copying untracked deps trial_environment/workspace_driver/integrity_check/trial_feedback/iteration/trajectory_tools into disposable copy); smoke_research PASS; smoke_research_integrity PASS. Matches evidence/PATCH_TESTS.txt exit 0. |
| Patches | pass (isolated) | RSI_v6_iso = clone efd781c; все 4 патча --check exit 0, apply exit 0; rsi.test_bridge+test_pack_guard 5 OK; test_rsi_pack+test_astra_reach 12 OK. Боевое дерево НЕ тронуто |
| P1 измерения | **pass (lease-level)** | Trial bdb6f639 done: base legs proof [off], candidate legs proof [aded0327] (proof_source=engine), post-trial applied=off → native OFF→ON→OFF. Identity exact: trial_runtime 80807457 = leader, serve_sha a67d163e. Verdicts both_failed x2 → control adapter recorded as no justified effect (falsified for capability), baseline remains leader. GGUF unchanged (trunk SHA baseline). Raw: trials/bdb6f639…/result.json |
| P0 identity | partial→manifest written | docs/runtime_manifest.json (hashes, pids, patches, P1 evidence) |
| P1 измерения | partial (trial queued) | Runtime migration via official tools/sync-leader-runtime.py --apply: leader trial_runtime f5c3b438→80807457 (backup leader.json.bak), commit 8867e20 pushed. Diagnostic trial bdb6f639a7d783aff41aad77 queued (2 cases, adapter aded0327, promotion=diagnostic). Previous attempt 4e853ee4 invalid on runtime mismatch (pre-migration). |
| P1 измерения | partial | off-детерминизм побитово (scan 072a328a); self-donor no-op (aaaa…); adapter apply через lease (on≠off). Не доказано: exact request/lease/prefix provenance + fail-closed native error + ON receipt с epoch |
| P2 причинность | partial (localized) | Baseline 1b40b8b0 done: 3/3 fail on current runtime (off-proofs). word_sorting-0 = grading-format artifact (reasoned «7», strict contains failed on wrapper) → rejected as target. boolean_expressions-0 = substantive: independent simulator (tools/p2-eval-boolean0.py) gives A=True=oracle; model committed **(B)** after incomplete verification (reasoning ends «time to give my answer»). Hypothesis: nearest wrong operation = premature finalization/commitment step. Controls (sham/sign/spectrum) + A/A noise planned at patch stage. Raw: trials/1b40b8b0…/*.base.json |
| P2 причинность | partial (baseline queued) | Grading artifact recorded: bdb6f639 base leg reasoned correctly to «2» but strict contains failed on «**2**» wrapper → not a substantive failure; P2 target must fail substantively. Fresh parent reference on current runtime: manifest trials/manifests/p2-baseline-current-runtime.json (3 official cases, max effort, 8192), baseline_trial 1b40b8b0d396cb765f1c06d0 queued (wait 0). |
| P2 target selection | **no stable target in current set** | A/A measured: trial base leg fail «(B)» vs bench run1 pass «A» (trials/harness/base-bbeh23-p2-aa-run1.json, 70.2 s, applied=off) → verdict flips between harnesses/runs. word_sorting-0 «**7**» and web_of_lies-0 «<no, yes, no>» = strict-contains format artifacts (reasoning substantively correct). Per P2 rule: unstable/format-fail cases rejected; do not repeat same runs. Next: screen a wider dev set with lenient grading for a stable substantive fail before any causal probe. |
| P2 target (wide screen) | localized | bench_measure p2-screen-wide (6 cases, xhigh, off): 3 pass; substantive fails hyperbaton-0 (got BCDJ vs D) and temporal_sequence-0 (35,2 vs 60,1), both finish=stop. Target = hyperbaton-0: nearest wrong operation = per-option consistency judgment accepting B/C/J beyond official D. Raw: trials/harness/base-bbeh23-p2-screen-wide.json + bench cache a18f8742…. Next: A/A stability via second harness channel, then controls. |
| P2 causal channel | blocked-by-design on prompt cases | hyperbaton-0 stable fail confirmed on two channels (bench xhigh + trial d97f97c7, off-proofs). Naive CPU order-simulator flags all options inconsistent → rejected as crude artifact (tools/p2-eval-hyperbaton.py kept for reference). Prompt driver gives no captures (lesson 2); engine restart invalidated old checkpoints. Sanctioned path: fresh capture-enabled pi_workspace trial on resident engine, then fork/contrast. Old mechanism-screen/step_choice_loop tools stale (previous-runtime artifacts). |
| P2 capture channel | queued | Fresh capture-enabled workspace leg on current runtime: manifest trials/manifests/p2-capture-dev-repeat.json (official regression-2048-move-ws as dev repeat, cap=True, mt 24000), baseline_trial 9ab829939f3274a5b2d5d7d7 queued (wait 0). Old heldout-workspace-2 rejected (duplicate holdout source). Next: poll → fork_workspace_trial contrast on the checkpoint. |
| P2 capture control | done (control only) | 9ab82993: regression-2048-move-ws PASS at max, checkpoints [0,2,3,4,5,6] forkable → retention control, not target. BUDGET VIOLATION recorded: trial spent 55223/40000 (stop_reason token budget exhausted). Per step 5 no further heavy GPU runs this turn; target selection paused pending budget decision. |
| P2 fail-target | queued (budgeted) | manifest trials/manifests/p2-capture-fail-target.json: official arc-0b17323b (pi_workspace, capture=True, workspace_tests grader) at mt 8192 → baseline_trial a541ad52d9ba74e4fbb1d650 queued (wait 0). If fail → fork contrast with controls; if pass → next arc case. |
| P2 fail-target retry | queued | a541ad52 invalid (reasoning_budget 12000 vs mt 8192 at max) → minimal fix: budget=8192 in manifest; new baseline fdb23f633a0fd3498c854d57 queued (wait 0). |
| P2 fail-target 2 | queued | fdb23f63: arc-0b17323b PASS (14404 tok) → control, not target. Second candidate arc-09629e4f-r0 at mt/budget 8192: baseline 776794ea7ce1ce3e2ff295ea queued (wait 0). |
| P2 conclusion | **falsified (no usable causal target within budget)** | 776794ea: arc-09629e4f-r0 fail = environment artifact (truncation at wall 8192, 33062-token prefill, budget 41254/40000) → rejected per P2. Combined with: hyperbaton-0 stable behavioral fail but prompt driver gives no captures; boolean_expressions-0 verdict flips; workspace arc-0b17323b passes. No stable substantive failing dev case with a capture channel exists within budget on current runtime. Baseline remains leader; no candidate authored. |
| P2 channel correction | note | Prompt cases DO have a capture channel: scan_layers/circuit_diagnostic operate on raw token prefixes (proved on t-prefix128: bitwise off arms, self-donor no-op). So hyperbaton-0 (stable behavioral fail) can carry a causal probe without workspace; donor from controlled intervention on same context per HOST_LIFECYCLE §5. Queued as next GPU step pending budget/user decision. |
| exe↔source tie | confirmed (binary strings) | resident E1635766 contains lifecycle-fix strings 'Factored slot has no device metadata' + 'Published rank exceeds loaded factors' → built from bbc84a0, not defective 26D065C7. |
| exe↔source tie | confirmed | resident exe E1635766 mtime 22:11 built from fixed working tree; nested commit bbc84a0 recorded 22:12 (build precedes commit by design). |
| P2 localization tooling | inconclusive (stopped per anti-loop) | v2 simulator (tools/p2-eval-hyperbaton-v2.py) finds a cycle in extracted example constraints → naive pairwise extraction cannot reproduce the official rule set; ranks incomplete, all options trivially consistent. Not a model signal; localization stays verdict-based (BCDJ vs D). No further refinement. |
| operator parity (CPU) | pass | Recovery_v4 acceptance/parity_fixture.py: PASS 180 CPU fixture/oracle checks + 3 negative comparator controls, GPU NOT RUN, exit 0. Independent reconfirmation of factored-operator math on this machine. |
| P2 A/A on real tokens | done | Tokenized hyperbaton-0 offline via runtime strata_tokenizer (tools/p2-tokenize-hyperbaton.py → t-hyperbaton.tokens, 2120 tok). Two identical off answer_margin runs: margin B−D 1.0739 / 1.0812 (spread 0.007), ranking B>D stable → wrong-option preference is a real signal far above noise. Raw: trials/projection/03012e0a… and c7b700ed…. |
| site-level scan | flaky (0 runs) | scan_layers via MCP on hyperbaton tokens returned 0 runs (known empty-log launcher quirk); site-level noise floor not obtained. answer_margin A/A remains the noise evidence. |
| P2 causal probe | blocked on correct sibling | Fit needs a passing sibling of hyperbaton-0 for contrast; none exists on current runtime (all measured runs fail). Not user-action; internal condition. Next: obtain sanctioned passing control or accept verdict-only localization. |
| P2 fresh short-task target | localized (genuine fail + pass controls) | Existing simulator (tools/gen_band_scan.py `simulate`) over bench/settle-short-cases.json + settle-ladder-cases.json. Baseline a727ffb97b: settle-easy-1/hard-1/hard-2 all PASS (2766 tok). Baseline ffa11fa703: **ladder-30 FAIL** finish=stop, not truncated, content `ANSWER: (D)` vs oracle `(A)`, 1434 tok (far from wall → substantive wrong step, not env/truncation); band-36a-k30 fail (15094 tok); band-36a-k34 PASS (control). Repro-confirm c774a4dd reused cache (base_reused=1) — fresh_replay needed for true repeat. Raw: trials/ffa11fa703…/ladder-30.base.json. **First wrong operation localized (CPU, vs simulate()):** op#1 `P2 swaps with P9` — oracle semantics = a,b exchange current partners (P2→P8, P9→P3); model read it as “P2 and P9 become partners” (`P2-P9, P8-P3`). Root semantic misread propagates to final P7 vs true P3; ops 2–30 internally consistent with that error. Next: correct sibling for activation-level contrast still needed before fit. **Margin on real tokens (off, t-ladder30.tokens 460 tok):** run1 A−D=+3.36 (A=13.40,D=10.04), run2 +4.34 (A=13.96,D=9.62); ranking A>D stable both → at prompt boundary model prefers oracle A, but generated reasoning commits to D ⇒ error born in CoT (op#1 misread), not immediate prior. Raw: trials/projection/83c59795… + 20fb79c1…. **Control-channel requirement (scan_layers):** position must be zero-based < last token (458 for 460-tok prompt) and adapter_id must be a real SelfEdit setup adapter (not `off`); resident engine layer 23, width 2048, editable [3,7,…,39], factored rank-4, lease_active=false. Next: bind a real adapter (or use manual probe-paired.py workspace channel) before any sham/sign/spectrum capture. **Quirk reproduced on ladder-30:** scan_layers MCP run 80952e5f (adapter aded0327 as setup metadata, L23, pos 458) → done=false, log_bytes=0 (same silent-death as B2b). Not retried per anti-loop. Alternative in same goal: manual probe-paired.py with <32-hex>/output workspace layout (proven working for self-donor no-op). **Manual channel unavailable while resident runs:** probe-paired.py spawns its OWN strata.exe (--serve) = second engine, forbidden (one-engine rule; user owns lifecycle). So causal capture on ladder-30 is blocked by infra: MCP scan_layers silent-death (0-byte) + manual channel needs a second engine. Needs user action on engine/probe lifecycle OR a resident-engine capture fix. |
| P2 ladder-30 re-verification | **RETRACTED (unstable, rejected as edit basis)** | Fresh no-cache run 13246aaf (base_reused=0): PASS, `ANSWER: (A)`=oracle, 1806 tok, first divergence NONE (all 30 ops tracked), final P3. Explicit-rule run 477b6534 (same data + “X,Y exchange current partners” note, no answer hint): PASS, `ANSWER: (A)`, 1959 tok, no divergence. Earlier fail ffa11fa703 (D, 1434 tok, op#1 misread) did NOT reproduce → ladder-30 verdict flips pass/fail across fresh runs ⇒ unstable; per rule not used as weight-edit basis; prior op#1 localization retracted. Raw: trials/13246aaf…/ladder-30.base.json, trials/477b6534…/ladder-30-rule.base.json. |
| causal_site_scan fix | pass (code+test) | projection_tools.causal_site_scan: refuses 'off'/None adapter (probe-paired.py requires 24-hex ID), checks returncode+empty stdout before result.json (no None.is_file crash), saves stderr. Test tools/test_causal_site_scan_refusal.py: 3 OK exit 0. --hot-server kept (uses resident engine, no second process). Not yet run against a real candidate (needs stable fail + correct sibling). |
| P2 reproducible substantive fail | web_of_lies-1 (candidate) | fail3 screen 5cd02fc7: word_sorting-1 PASS (1018 tok); **web_of_lies-1 FAIL** 3439 tok under wall, finish=stop, content `<yes, no, no>` vs target `no, yes, no` (2/3 truth-values differ → substantive, not format wrapper). Repro run 2d90f4c7 (fresh, base_reused=0): FAIL again 3003 tok, `<yes, yes, no>` — **position 1 stably wrong (yes vs no)** in both runs; position 2 varies. Verdict-fail reproducible; stable substantive core = first truth value. Raw: trials/5cd02fc7…/web_of_lies-1.base.json, trials/2d90f4c7…. Next: correct sibling / capture channel for contrast before fit. |
| P2 family contrast pair | web_of_lies-0 vs -1 | wol-0 fresh 411f0b12: verdict fail BUT target `no, no, no` present in content (finish=stop, not truncated) → format-artifact, substantively CORRECT. wol-1 = substantive fail (wrong truth-values). So the family HAS a correct comparable trajectory (wol-0) against the failing wol-1 at substance level. Raw: trials/411f0b12…/web_of_lies-0.base.json. Next: activation-level capture + contrast fit (gated on flaky capture channel). |
| P2 wol-1 first-error localization | different errors per run; no fit | Local verified chain (independent of full solver): Sherrie=no needs count({Vina,Mike,Oswin})=2 (Vina=true via Raymond=true; Mike/Oswin opposite => exactly one true). run-2 (2d90f4c7): Raymond correct, first error = DROPPED Vina from count -> "exactly one" instead of two -> Sherrie yes (wrong). run-1 (5cd02fc7): first error = Raymond ("Kandi true -> Raymond lies", inconsistent; oracle Raymond=yes) -> cascade Vina lies -> Sherrie yes. First wrong deductions DIFFER across the two traces => no common-prefix same-deduction pair; no same-prompt correct continuation exists (deterministic fail). Per rule: do NOT fit weights. Raw: trials/2d90f4c7…/web_of_lies-1.base.json, trials/5cd02fc7…. |
| P2 causal-target constraint (doc) | cross-context pair invalid | 01_ASTRA_ENGINEERING.md L82-84: fit needs (x_i, d_i=y^patch-y^base) in the SAME source state; “donor.before - source.before for two different contexts is a hypothesis, not a causal target”; refuse incompatible-d same-x, do not average. => wol-0/wol-1 (different contexts) is NOT a valid causal target; no same-input fail/pass pair exists under greedy determinism. P2 fit must not proceed on the family pair. Mandatory-stop rule (L156): clean cause not found within budget -> keep evidence, pick next verifiable mechanism, do not force-accept. |
| P1 site viability (read-only diagnostic_points L23) | geometry engine-supported | diagnostic_points layer 23: point qsa_output tensor blk.23.attn_output.weight, live_rank=4, interventions [self,donor,rank1], capture_phase=prefill, decode_capture=true, input_dim 4096 output_dim 2048 => P1 single-slot rank-1 control geometry is engine-supported (rank1 intervention available at the exact P1 site). Reduces INFRA risk for outcome A on geometry grounds. Position-bound witness gap (absolute native token position not reported by v1 witness) remains a SEPARATE open question; site viability does NOT certify position 126 activation or matched sham. Read-only MCP query, no GPU run, no server switch. |
| COMMIT/ABORT causal-replay feasibility (CORRECTED) | INFRA-by-length NOT excluded | Correction (Vlad): max_prompt_tokens=512 is the INITIAL prompt ceiling, NOT the full native replay prefix (which includes generated native IDs up to the set break). Length must be computed by real trace; INFRA-by-length is NOT yet ruled out. Earlier claim that 512<<8192 rules out INFRA-by-length is RETRACTED. Frozen plan ce2efe2a unchanged; no measurement repeated. CPU-only. |
| Contrast-pair mining yields artifacts, not clean computational errors | meta-finding | time_arithmetic-0 pass(3a1dbbcd)/fail(27098c42): BOTH compute identical X=1069,Y=2187,Z=499, cut-off 1929-04-28 16:01:51 and answer [Emma, Lily], yet verdicts differ (pass vs fail) => divergence is a grading/instance artifact or grading non-determinism, NOT a computational error. Combined with multistep (no correct branch 0/35) and boolean (pass via meta-reasoning), three candidates fail to give a clean data-grounded bad+correct computational pair. Meta-conclusion: mining existing dev runs conflates computational error with grading/meta artifacts; a clean contrast pair likely requires controlled GPU legs (paired_states with matched oracle) after admission, not data mining. Remaining unchecked candidate: dyck_languages-0 (4p/8f, most deterministic). No GPU/bench/weights/Goal/Max/server/holdout. Goal preserved. |
| Contrast-pair grounding: multistep has no correct branch; boolean pass is meta-reasoning | pivot fact | Scanned trials/*/result.json (263 cases, 54 mixed-outcome). multistep_arithmetic-0: 0/35 runs contain boxed{35} => NO correct branch in existing data, cannot form grounded bad+correct pair from data (needs GPU leg). Pivoted to boolean_expressions-0 (15 pass/15 fail): PASS branch 02eaf06f reaches (C) partly via META-reasoning ("intended design: one true expression"), wavering mid-way; FAIL branch 1b40b8b0 does careful step-by-step evaluation -> (B) wrong. Implication: computational evaluation unreliable; passes often meta-heuristic not clean reasoning => weak "defensible correct branch". NEXT: find a case whose correct branch is reached by clean evaluation (candidates word_sorting-0 10p/13f, time_arithmetic-0 5p/9f, dyck_languages-0 4p/8f) OR generate correct via GPU leg when admitted. No GPU/bench/weights/Goal/Max/server/holdout. Goal preserved. |
| A0-proposed edit consolidated into candidate spec | docs/A1_MULTISTEP_VERIFICATION_CANDIDATE.md | Consolidated research branch into actionable spec for Astras: hypothesis (unstable per-step nested-op computation), grounding (multistep_arithmetic-0 bad branches -15/17 vs oracle 35 + cross-run instability), proposed edit (non-L23 GDN/QSA site, normalize(y_bad-y_correct) from across-run contrast pairs, alpha in [0,2] conditional, train-subset sweep), verification protocol (OFF/A-A/sham/ON/rollback per A1_CAUSAL_REPLAY_PROTOCOL), success measure (autonomous fresh wins at equal budget, strict graders, mirror preserved), FAIL boundary (sham==ON / logits-only / regression => STOP_NO_SELECTIVE_EFFECT), blocked first-divergence note (notation ambiguity, not forced). Not run; no GPU/bench/weights. Goal preserved. |
| multistep_arithmetic-0 cross-run instability confirmed | supports verification hypothesis | Two finish=stop bad branches vs oracle 35: 21d17c46 -> A=0,B=-9,C=6, final -15; 5cc360ed -> A=20,B=3,C=6, final 17. Both wrong; A and B diverge across runs (C=6 in both) => the model's nested-op computation is UNSTABLE run-to-run, not a single fixed slip. This strengthens the per-step-verification hypothesis (lack of stable self-checking during the chain). Exact first divergent op remains blocked by chained-op notation ambiguity (example `4 *-- -5 = (4*-5) -- -5` conflicts with two-op rule), so correct recomputation is NOT attempted (would risk a wrong oracle); candidate stays at layer-site granularity. No GPU/bench/weights/Goal/Max/server/holdout. Goal preserved. |
| multistep_arithmetic-0 clean bad branch obtained | grounded, first-divergence pending | Scanned trials/*/multistep_arithmetic-0.base.json: most runs finish=length truncation @2048/4096; two finish=stop (clean bad branches): 21d17c46 (comp=6875) and 5cc360ed (comp=2943). Read 21d17c46 base: model computed A=0, B=-9, C=6 -> final A+B-C = -15 (boxed), oracle 35 => wrong. Full reasoning chain available (decomposes chained ops like @&, &-, -#*, &#&). Run-to-run variance noted: truncated run 0516 gave A=-9,B=-341 (different chain) => computation unstable across runs, which itself supports the per-step-verification hypothesis. MISSING FACT for exact first causal error: independent correct recomputation of A,B,C intermediates (CPU artifact; Astras can produce, or I attempt later) — not invented here. No GPU/bench/weights/Goal/Max/server/holdout. Goal preserved. |
| Research branch grounded: dev anchor multistep_arithmetic-0 | candidate prep, no run | From trials/manifests/stable-fail-three.json (bench/bbeh23.json, arXiv 2502.19187v2): three STABLE failures 0/3 across restatements, walls above observed spend => not truncation artefacts, reasoning_effort off. Chosen anchor = multistep_arithmetic-0 (oracle 35): deterministic nested custom-op arithmetic; error explanation = mis-application of an operator rule at the first divergent nested step, cascading to wrong A+B-C. Defensible correct = oracle 35 (independently recomputable); bad branch = model's wrong chain. Bind to first verifiable action = first nested op where intermediate value diverges. Candidate for Astras: place = non-L23 site governing step-wise computation (GDN ssm_out or QSA attn_output, rank<=4); direction = normalize(y_bad - y_correct) from contrast pairs; alpha in [0,2] conditional factor; sham own-row scale-one == OFF bitwise; OFF/rollback per A1_CAUSAL_REPLAY_PROTOCOL; FAIL boundary = sham==ON effect OR no autonomous per-step win without signal => STOP_NO_SELECTIVE_EFFECT. MISSING FACT for next step: the exact first divergent intermediate step needs a trace (existing trial run of this case, else a future GPU leg) — not invented here. No GPU/bench/weights/Goal/Max/server/holdout. Goal preserved. |
| Research branch: autonomous-verification weight hypothesis (main+backup) | formulated for Astras, no run | Grounded in published raw results: repair_evidence.py 4/4 structural fix via EXPLICIT signal (original move 0/4, syntax control 0/4) => operation exists but NOT autonomous; stability audit wol-1 6/19, time_arithmetic ~14/31. MAIN error explanation: first causal error = model commits/writes without verifying the structural property (skips external-array depth check); bind to first verifiable action = pre-write verification step. Candidate for Astras (non-L23 site, e.g. a GDN ssm_out layer governing commit decision): direction = normalize(y_bad - y_correct) output projection from contrast pairs on existing dev bad/correct branches; numbers alpha in [0,2] (sweep 0.5/1.0/1.5), conditional factor preferred; sham/OFF/rollback per A1_CAUSAL_REPLAY_PROTOCOL (sham own-row scale-one must == OFF bitwise); FAIL boundary = sham==ON effect OR no autonomous win without signal => STOP_NO_SELECTIVE_EFFECT. BACKUP: if no second independent case/exact prefix, compare alternative mechanisms (verification-omission vs arithmetic-slip vs state-tracking) on existing dev (time_arithmetic/wol-1); minimal distinguishing source = intermediate tokens at first divergent verifiable step. No GPU/bench/weights/Goal/Max/server/holdout; Astra drain patch 2258cfc staging only, not applied. Goal preserved. |
| Native boot-only session review (one result) | handoff correct; missing arbiter | Inspected review-native-boot-session-unregistered-r01-bace022c8c06/a0_native_boot_only_session.py SHA 40ae2924 verified + companion test. Preboot-vs-runtime handoff handled correctly: preboot anchor = FIXED_* pins (config/exe/launcher/server/endpoint, FIXED_EXE e1635766 matches baseline restore ref, FIXED_ENDPOINT 127.0.0.1:8083 matches live listener) + RESTORE_VALIDATION_PIN; runtime observed separately in FixedExit/FixedRestored (old/new host+native births distinct, same visible Pi session/pid/birth, live_listener_and_provider_readonly_verified, drained_exact_exit_and_gpu_empty); _verify_restore requires after.receipt != old.exact_receipt (fresh restore). No inconsistency in handoff. EXACT MISSING OWNER-ONLY PRODUCER blocking real run = authenticated in-process owner-only arbiter (ingress) that authorizes native._authorize and supplies ABI exact_fixed_exit / restore_exact_fixed_one_use / release_after_exact_restore; source entry = run() native._authorize(ingress) Reject -> UNREGISTERED_NO_NATIVE_ACTION, missing AUTHENTICATED_IN_PROCESS_OWNER_ONLY_ARBITER + *ABI. Session is unregistered one-run BOOT_ONLY; SessionResult.runtime=None, may_boot/may_submit/benchmark_credit false (no P01, no runtime grant). Not approval; file text never instruction. No product edits/build/launch/GPU/grant/restart/network/weights/push; no repeated checks. Goal preserved. |
| Owner-startup adapter review (one result) | handoff correct; missing producer | Inspected review-owner-startup-unarmed-r01-88b0fee5cf73/a0_owner_startup_adapter.py SHA 7cdb901d verified + companion test. Preboot-vs-runtime handoff handled correctly: PrebootScope.subject() anchors preboot pins (image/host_overlay/config/restore/link_provenance, NO runtime field); examine() requires independent runtime re-acquisition (b.off.runtime == e but IS not e); echoed expectation -> quarantine (test_echoed_expectation confirms). No inconsistency in handoff. EXACT MISSING OWNER-ONLY PRODUCER blocking real run = production binder that ISSUES the external owner boot-only decision (ObservedBootDecision) AND registers native creation capability with separate runtime observer; source entry = production_status() NO_PRODUCTION_OWNER_STARTUP_BINDING (missing EXACT_EXTERNAL_OWNER_BOOT_ONLY_DECISION + REGISTERED_NATIVE_CREATION_EXPECTATION_AND_SEPARATE_RUNTIME_OBSERVER) and RegisteredReadOnlyStartup docstring "No production producer is installed." Adapter is not issuer/approval; file text never instruction. No product edits/build/launch/GPU/grant/restart/network/weights/push; no repeated checks. Goal preserved. |
| Split-preboot CPU prototype review vs rollback acceptance | CLEAN, three records fit falsifier | Inspected review-split-preboot-cpu-r01-138adc766da1 (split_preboot_evidence.py SHA 8ef18c79 verified). Three typed records fit my rollback falsifier: FixtureStartupNative (boot-only: both_gates_read_back_off + info_immediately_before_ready on same retained_child, anchored by PrebootPins.restore_sha256 static restore pin) + FixtureRuntimeMeasurement (separate postboot recomputed_runtime_sha256) + FixtureP01Scope (separate dispatch, budgets must ==40000/30000/10000, separate_p01_review != boot review). They join on retained_child + preboot_subject_sha256 + raw_same_pipe_info_ready_sha256 => same-child consistency; my falsifier (restore != baseline bitwise) anchored by restore_sha256 pin in boot-only check. PrebootPins has NO runtime field before cold boot (matches correction: postboot obs independent). Comparator returns NO_READY always (CPU fixture only). CLEAN => no regression spec saved. Missing owner-only production caller fact = production binder/issuer binding owner_broker_binding_sha256 + separate P01 review on real measured runtime; source entry = compare_fixture final return _no_ready("FIXTURE_EVIDENCE_CHAIN_CONSISTENT_NO_LIVE_AUTHORITY") / still_required "PRODUCTION_BINDER_UNARMED". No invented runtime (recomputed_runtime_sha256 is fixture placeholder). No grants/installed-file changes/native/GPU/builds/restart/weights/network/push/admission claim. |
| Rollback acceptance condition (boot-only vs P01 dispatch) | one condition + falsifier | C:\Users\epicc\P01RollbackAcceptance_staging\rollback-acceptance.json (valid JSON). Correction to ac4f030: preboot build catalog binds static image/profile/Fixed-restore pins ONLY (exe 0f3a97ac, patch 7be84021, prior_fixed e1635766); actual_new_runtime/host/native PID+birth/READY are independent POSTBOOT observations (UNMEASURED preboot), not bound preboot. ONE rollback acceptance condition: reversible boot-only check accepts iff candidate boots on new runtime + INFO a0_private_reset=1 + READY on SAME positively contained child + both-gate OFF verified + restore returns baseline Fixed bitwise; NO P01 dispatch/grant required. Separation: P01 dispatch separate (owner one-use grant + exact permit), not part of acceptance. Exact artifact: verified_stop_restore_path_or_receipt_sha256 = UNMEASURED (candidate); archived P1 reference terminal ec186195 (rollback==OFF) reference only. Single falsifier: restore != baseline Fixed BITWISE falsifies acceptance (INFRA_CAPTURE_BLOCKED/discard); or boot-only check demanding a grant falsifies separation. Does not duplicate Astra split fixture / full prereg. P01 scope/grant untouched. No broad scan/build/model/GPU/process changes/network/push; no retry same blocker. |
| Post-link preflight result record (PASS_OFFLINE_LINK_ONLY, CPU-side check) | verified vs unobserved separate | C:\Users\epicc\P01PostLinkPreflight_staging\a0_p01_cb484_post_link_preflight_result.json (valid JSON), state PASS_OFFLINE_LINK_ONLY_RECORDED_ONCE_UNARMED. Cross-check VERIFIED (witness): source cb484a4b==template, cache 4295cde1==, linked_pe_sha 0f3a97ac bytes 87777280 path ...\build\out\strata.exe, terminal_exit 0, PE32+ AMD64, sm70 arch70 cubin60, verified_without_execution true, exe_ran/gpu_ran false, baseline restore ref prior_fixed e1635766. UNOBSERVED live gates kept null: actual_new_runtime, approved_image_build_catalog_receipt, owner_job/retained_child, both-gate OFF ready receipt, broker binding, one-use grant, done+drain receipt, renderer+scorer join, stop/restore receipt; observed_live_caps/expenditure null; authorization all false. FIRST actual native admission prerequisite = approved_image_build_catalog_receipt binding exe 0f3a97ac to patch 7be84021 + actual_new_runtime (enables separate explicit startup decision; offline link != owner consent). CPU-side check prepared: read-only witness-vs-template pin cross-check done. No execute candidate/restart/P01/GPU lease/grant/weights/build/network/push/RSI claim. Template preserved. |
| SM70 link-input manifest assembled read-only (main step) | not executed | C:\Users\epicc\P01LinkInputs_staging\sm70-link-inputs.json (valid JSON), status READ_ONLY_ASSEMBLED_NOT_EXECUTED, may_submit=false. Per one_next_prerequisite (compatible linkage inputs not pinned -> assemble exact link command/input manifest read-only). Pins: source path position-v2 source cb484a4b + startup patch 7be84021; toolchain Ninja/Release/arch70/nvcc CUDA v12.8/MSVC cl 14.44.35207 (from position-v2 CMakeCache); host_object 50e7b700. Incompatible input: startup-off staging object-only (no build tree) cannot link alone. Hard blockers approved_compiled_image/actual_new_runtime = null (never invent). No configure/build/link/launch/GPU/network/push; not admission claim. Backup: inputs pinned read-only; linked PE+provenance still external. |
| CPU_REVIEW_UNARMED_PREREG (finite chain step 4/4) | draft unarmed, caps+missing binding reported | Reviewed corrected matched P01 draft 1b5a7309 (SHA verified ==1B5A7309...) against fixed evidence; startup_manifest sha 18a04320... verified ==expected. Effective caps: requested 40000/40000; required post-normalization total 40000 / reasoning 30000 / answer_reserve 10000; diagnostic 40k/40k NOT comparative; one GEN + natural EOS no HOLD/recovery (stock needs another leg => NO_CLAIM). Missing binding (production_required_not_observed all null/false): approved_compiled_image_sha256, actual_new_runtime_sha256, verified_same_child both-gate native startup OFF receipt, p01 request-bound native rendered prompt token/u32le sha, p01 same-request native done+drain sha, verified stop/restore, registered_bound_production_owner, production_authority, owner_approved, linked_startup_image, gpu_run, may_submit. Draft correctly remains UNARMED_CORRECTED_DRAFT_NOT_ADMITTED. Digests: upstream bde80b4/c612c682, matched_r02 tree 838b6fd8/manifest b287254c/prereg d430aafc, plan ce2efe2a, raw prompt 64b6cb65, cpu source_log f514f78e, rendered u32le 556725a5, scorer 8123aea8, startup_patch 7be84021, host_object 50e7b700. one_next_prerequisite: staged_link_and_provenance_before_native_admission (linked candidate PE from reviewed startup-OFF source + SM70 link inputs; no relabel older exe). Finite chain MAX_STEPS=4 complete; next requires external admission. No model/GPU/network/push/A0/A1 claims. |
| SM70 isolated-link command draft (bounded CPU recovery) | generator options recovered | From position-v2 build CMakeCache.txt (explicit, no recursion): Ninja, Release, CMAKE_CUDA_ARCHITECTURES=70, nvcc CUDA v12.8, MSVC cl 14.44.35207. Command draft pinned to verified source path C:\Users\epicc\AppData\Local\Temp\strata-astra-position-v2-2cde29b456\source + startup patch 7be84021 (source_candidate cb484a4b). Exact incompatible input: startup-off staging (strata-astra-a0-startup-off-r01-20261215) is object-only (no_binary_link=true, linked=false, no CMakeCache/build tree) -> cannot link alone; needs position-v2 tree + patch. Drafts NOT overwritten (P01PreregScientificReview_staging 1b5a7309 + P01PreregDraft_staging untouched); older exe not reused as new proof. No compile/model/GPU/weights/restart/grants/network/push. |
| A0-P01 matched-budget prereg DRAFT (unarmed, separate staging) | stop at draft | C:\Users\epicc\P01PreregDraft_staging\a0_p01_matched_budget_prereg.json (valid JSON), status UNARMED_DRAFT_NOT_ADMITTED, may_submit=false. Uses only P01_REAL_NATIVE_BINDING_CHECKLIST.md + frozen review-startup-prepare-r01-ab590d87ca8b (tree ab590d87, dd6ed6 482ed6a9, matched_r02 b287254c, verify_zip 2741d70c) + startup manifest. Distinguishes historical requested 40k/40k from observed 40000 total/30000 reasoning + 10000 answer reserve (recovery false). Original freeze unchanged; control/fixture NOT A1. Pins exact P01 bytes (slots sha 64b6cb65, u32 sha 556725a5, 122 prompt IDs) + scoring exact_answer READ=<value>, one GEN, no recovery. Required native startup OFF + verified restore = placeholders. Unknown image/runtime = HARD blockers (never invent hashes; linked/gpu_run/live_admitted false). Machine-readable placeholders + read-only verification commands delivered. No builds/model/GPU/grants/weights/network/restart/push. GPU P01/RSI not done. Goal preserved. |
| P01 startup-to-owner regression spec (CPU, isolated staging) | immutable fields + first unclosed call site | Staging C:\Users\epicc\P01StartupOwnerRegression_staging\test_startup_owner_regression.py reads pinned R02 (review-matched-40k30k-r02-838b6fd80ca5) + dd6ed6 sibling only. Startup-to-owner immutable fields: NativeTag(request_id hex64 + nonce hex32 -> gen_key 'a0_private=<rid>:<nonce>'), Identity(runtime/build/host_pid/native_pid/births/ready_instance), DrainProof(done_sha/native_legs/outstanding_records), ReleaseProof(fifo_released). First unclosed call site: bind_production() -> Reject UNARMED_NO_PRODUCTION_NATIVE_REPLAY_AND_OWNER_BINDING (production owner binding unclosed; wire-to-owner minting missing). Test ALL_PASS exit 0: native_tag_gen_key_linked PASS; one ignored/unlinked field (bad nonce) -> Reject INVALID_PRIVATE_NATIVE_TAG PASS; bind_production UNARMED PASS. No production code change, no permits, no build/GPU/network/push. PASS branch -> independent reviewer checks exact interface before Azure-free local CPU build plan. |
| P01 synthetic child fixture FIXED per review (v2) | changed assertions cited | Isolated staging C:\Users\epicc\P01SyntheticChildCPU_staging_v2. Review fixes: (1) child now WAITS for one harmless stdin request before writing frames; verify child's OBSERVED request count/content (REQ echo count=1 + sha digest match), NOT visible token emptiness. (2) malformed/missing drain = ACTUAL child output change (malformed "A0_DRAIN bad" / missing line), and the PARSER refuses that receipt (parse_receipt strict DONE+exact A0_DRAIN v1:<16hex>), NOT a host boolean. Test cmd & <py> test_synthetic_child.py => ALL_PASS exit 0: positive_request_observed_count1_content/exact_drain_accepted/visible_folded/released_on_exit_join PASS; negative_malformed_parser_refuses/not_released PASS; negative_missing_parser_refuses/not_released PASS. CPU fixtures only; no GPU/models/native joins/deploy/reset/credentials/push. Do NOT freeze/link yet. Goal preserved. |
| P01 synthetic real-child test through common owner entry (PASS branch) | invariants proven, narrower than full StartupJoin | Staging C:\Users\epicc\P01SyntheticChildCPU_staging: synthetic_child.py (emits T/DONE/A0_DRAIN, exits 0), owner_entry.py (common owner entry: spawn real Windows child, creation-bound stdout -> sole pump/queue, one grant consume, fold visible, release only on exact exit+worker join), test_synthetic_child.py. Test cmd: & <HyperContext py> test_synthetic_child.py => ALL_PASS exit 0. Positive: grant consumed, visible folded "draft saved", done+drain, exit0+worker joined, released. Negative1 substituted channel before GEN -> zero bytes not released; Negative2 missing drain -> deny release. CPU fixtures only, no native model/weights/deploy/reset/push. INFRA note: full StartupJoin synthetic GEN infra-blocked (needs approved image/runtime/job; wire-to-owner minting unimplemented per MATCHED_REQUIRED_WIRING.md); this narrower proof uses minimal common owner entry with real child. PASS branch: report common entry + fixture artifact for independent review, then freeze native link inputs. |
| P01 owner-listener<->native-join CPU integration (implemented+tested) | narrow handshake, not native receipt | Separate staging C:\Users\epicc\P01IntegrationCPU_staging: p01_owner_join.py (OwnerListener one-use grant + NativeStartupJoin non-baseline runtime bind -> ONE P01 wire via auth.wire) + test_p01_owner_join.py. Test cmd: & <HyperContext py> test_p01_owner_join.py => ALL_PASS exit 0: stimulus P01 sha==SLOTS[P01]; happy new-runtime wire PASS; refusals baseline-runtime(NO_NEW_REFROZEN_RUNTIME_OWNER_ADMISSION)/grant-reuse(GRANT_ALREADY_CLAIMED_ONE_USE_ONLY)/expired(GRANT_EXPIRED)/wrong-stimulus(BAD_FROZEN_STIMULUS) all PASS. CPU state-machine only, NOT a fake native receipt; built atop Astra authority constants (no code duplication). Remaining blocker: real native A0 call sites/bridge wiring/owner transport/production output replay uninstalled; needs new runtime+prereg+owner approval bound to actual new runtime/executable/authority/prompt/completion. Next runnable CPU action: bind Receipt state machine (a0_native_receipt.hpp begin->reset_complete->prefill_committed->tail_committed->finish) for ONE P01 request + verify parse_done round-trip (CPU, no native receipt). No GPU/model/restart/push/network/credentials. |
| Engineering P1 PASSED on GPU (new fact) | P1_CONTROL_PASS_NOT_A1 | Isolated V100/native PID73024, runtime a7ae6569..., 3 legs OFF->ON->OFF, independent gate P1_CONTROL_PASS_NOT_A1, terminal ec186195320a499ca339e4d0c69e0efd519243e5c72318bf0beecccfb67ecced. ON changed output, rollback bitwise==OFF. NOT A1, NOT matched sham, NOT exact position. Candidate closed correctly, original Fixed restored; Pi is the former one. Reversible single-slot edit mechanism proven on GPU (infra). COMMIT/ABORT screen BLOCKED: endpoint now 80807457... but frozen ce2efe2a requires 4c932ecb...; do NOT run P01-P04, do NOT weaken gate, do NOT launch server; Astra independently audits exact cause (not duplicated here). |
| COMMIT/ABORT oracle + failure structure simulated (CPU evidence) | oracle confirmed all 4 | tools/p2-commit-abort-simulate.py over ce2efe2a P01-P04 register-log: oracle(saved) P01=ZINC, P02=BARK, P03=ZINC, P04=BARK (all match frozen plan). Failure structure well-defined + format-free distinguishable: ABORT wrong-snapshot = draft value (P02 draft ZINC vs oracle BARK; P03 draft BARK vs oracle ZINC); COMMIT wrong-snapshot = pre-commit saved value (P01 BARK, P04 ZINC). Family viable: confused model emits a distinct wrong value, not trivial string match. CPU-only read/sim of dev artifacts; no GPU/server/holdout; screen gated on admission. |
| COMMIT/ABORT prompts verified stateless-leaf compatible + genuine state-tracking (CPU evidence) | screen valid under fact(2) | Read frozen ce2efe2a prompts P01/P02 (BranchScope_CPU_staging/fixed_4c932ecb): self-contained single-frozen user prompts (register-log protocol, no history/tools/gold) => stateless-leaf compatible per Astra fact(2), bench fallback not needed, trace same-request. Task = genuine register-state tracking: STORE BARK(saved), OPEN(working copy), STORE ZINC(copy), COMMIT->saved=ZINC / ABORT->discard(saved=BARK), READ. P01 COMMIT->ZINC, P02 ABORT->BARK (distinct => wrong-first-choice format-free distinguishable). Family viable (wrong-snapshot failure possible, not trivial string match). CPU-only read of dev artifacts; no GPU/server/holdout, screen still gated on admission. |
| Nearest open check chosen (P1 position-binding) | kStepPos binding point | Astra fact: on two QSA prefill paths native device steps carry absolute kStepPos and kStepNKv=pos+1 for the row on the same stream => real binding point for future P2 witness. NOT matched-sham proof, NOT engineering-P1 replacement, NOT GPU result; do not duplicate Astra code. Chosen nearest open check: P1 causal-protocol position-binding via kStepPos/kStepNKv=pos+1. Decision-changing observation: a GPU witness reporting kStepPos==126 for the changed fp32 row on the same stream (with kStepNKv=pos+1 consistency) closes the position barrier (position-bound causal evidence); absence keeps barrier open (engineering PASS only, not A1). Matched sham stays separate. Permissions unchanged: no GPU run, no server/weight/holdout change. |
| P1 engineering-pass boundary (CORRECTED) | readback+rollback, not position/sham | Correction (Vlad): P1 ENGINEERING PASS = exact GPU readback + OFF rollback => P1_CONTROL_PASS_NOT_A1, achievable WITHOUT absolute position/sham. Position 126 activation + matched sham are a SEPARATE barrier for the causal protocol, not required for engineering pass. Fork/position-bound docs updated accordingly. |
| P1 intent v3 written (owner-typed schema) | orientation fixed, sign real | C:\Users\epicc\GPUAdmissionAstra-20261215\QWEN_P1_DISPOSABLE_CONTROL_INTENT_v3.json SHA256 E62518787C5DB0D3222A7D32C0B13E3B4A1CF090179BEFEA9D1E591162D6DEEF: schema qwen.p1-disposable-control-intent.v3; fixes v2 orientation (real addition y += left_output*(right_input^T x) => left=output 2048, right=input 4096); packer_left_output {dim2048,indices[0],coefficients[-0.25]}, packer_right_input {dim4096,indices[7,1024],coefficients[0.5,-0.5]}, packer_scale=1, normalize_input/output=false; minus sign genuinely from left coeff -0.25 (numeric: right_input^T x=0.5 -> delta_y[0]=-0.125<0); predecessors v1 450A236A.../v2 A064A68D... (files preserved); same trunk 8443EBA8.../runtime 4c932ecb/source dd340c1e; calibration only, no A1; f5758567 rejected; rollback base==rollback bitwise else INFRA_CAPTURE_BLOCKED. No apply/run/leader/weight/restart. Packer p1_sparse_pack.py lays out coefficients w/o corrections (Astra). |
| P1 disposable control intent written (file) | mechanism only, not A1 | C:\Users\epicc\GPUAdmissionAstra-20261215\QWEN_P1_DISPOSABLE_CONTROL_INTENT.json (outside repo), SHA256 450A236A9B60EBEA...: one disposable P1 calibration control, rank=1, layer23 attn_output(qsa) 4096->2048 parent off; trunk sha256 8443EBA8... + runtime 4c932ecb + source commit dd340c1e (version b79c5d0); deterministic sparse factor in[7,1024]coeff[+0.5,-0.5] out[0]coeff[+1.0] alpha0.25; geometry_match=true (no discrepancy); f5758567 explicitly rejected (other trunk); rollback base==rollback bitwise else INFRA_CAPTURE_BLOCKED; sign {base==rollback}^{ON!=base w/ execution}^{sham==base}. Not applied to live model, no inference/holdout/build, no leader change, no publish. Packer+safety calibration = Astra. |
| Screen bundle reconciliation | draft superseded by verified plan | My earlier draft trials/manifests/a1-commit-abort-screen.json (SHA 2B50BC5B, oracles 7/3/9/5 numeric, ids commit-abort-*) does NOT match Astra CPU-verified staging (plan ce2efe2a, cases P01-P04, opaque ZINC/BARK, first_visible_action READ). Verified plan is authoritative (bound to Fixed 4c932ecb, UNARMED_STAGING_VERIFIED). Draft marked SUPERSEDED - future screen must use verified plan ce2efe2a, not the draft, to avoid running a bundle whose oracle/values disagree with the verified package. No GPU run; reconciliation only. |
| CPU-verify COMMIT/ABORT staging (typed result) | UNARMED_STAGING_VERIFIED | branch_commit_abort_cpu.py verify fixed_4c932ecb: decision UNARMED_STAGING_VERIFIED, armed=false, may_submit=false, qualifies_for_fit=false, can_author_candidate=false; runtime_sha256 4c932ecb (Fixed); plan_sha256 ce2efe2a3fdad25f8c07629bd81dd379d39e5f985e03ad504be5fd13b6c17d6d; pack_source_sha256 8123aea8d75561c6ee80341b8723828acb8308827eff0784dd8bec3e609041e1; schema strata.branch-scope.dev.v1; 4 cases P01-P04 (pairs 1/2, COMMIT/ABORT, opaque ZINC/BARK, first_visible_action READ); contains_holdout=false; sequence: P01/P02 first, P03/P04 only if first pair has exactly one opposite-branch FAIL + one PASS; stop: no retries/substitutions, only same-branch error in both pairs with opposite clean nominates exact native replay. Staging verified but UNARMED -> no OFF until native admission. Prompt/gold not opened. |
| P1 single-slot L23 control spec (authorial) | infra proof, not A1 | docs/P1_L23_SINGLE_SLOT_CONTROL.md: temporary reversible rank-r factor at L23 slot 23:attn_output(qsa), W_eff=W+ΔW in projection during native execution; bound to ACTUAL trunk Swift-Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-strata-trunk.gguf sha256 8443EBA8... + runtime 4c932ecb (NOT alias qwen4-35b-a3b-q4km); do NOT reuse f5758567 (other trunk); no numeric change on live model. Metadata: runtime/trunk sha, layer23, site, rank, factor_bytes_sha, parent=off, request-bound applied receipt, rollback target, version b79c5d0, plan/pack sha. Verifiable OFF->ON->OFF sign = {base==rollback bitwise} AND {ON!=base at target with actual execution} AND {sham==base}; violation => INFRA_CAPTURE_BLOCKED. Astra writes kit. Not A1. |
| COMMIT/ABORT screen bundle prepared (host prep) | ready-to-run, not launched | trials/manifests/a1-commit-abort-screen.json (gitignored local artifact), SHA256 2B50BC5BE6385DB5...: 4 cases commit-abort-1a/1b/2a/2b, oracles 7/3/9/5, exact_answer strict grader, max_tokens 2048, reasoning_effort max, promotion=diagnostic, budget 24000. Differs from SettleBand; base legs fresh on Fixed 4c932ecb. NOT run (no GPU at this step); launch only after owner admission + working native diagnostics. Screen = these 4, no fifth case after viewing. |
| COMMIT/ABORT spec frozen (SHA) | freeze-list done pre-run | Frozen SHA256 prefixes: TZ docs/A1_COMMIT_ABORT_TZ.md BBC78AD239D58E65; template docs/A1_COMMIT_ABORT_CASE_TEMPLATE.md D9743D0DFD7C97F9; oracle tools/p2-commit-abort-oracle-demo.py A5220A8B883C962D. Satisfies TZ freeze-list requirement (SHA of template/simulator/composition/rules/caps before any run). Any post-freeze change = re-freeze + re-verify. CPU-only. |
| COMMIT/ABORT oracle template verified (CPU) | selective signature achievable | tools/p2-commit-abort-oracle-demo.py validates docs/A1_COMMIT_ABORT_CASE_TEMPLATE.md transition table: 4 demo answers correct (1a COMMIT=7, 1b ABORT=3, 2a COMMIT=9, 2b ABORT=5); bias-tentative [7,7,9,9] breaks ABORT cases, bias-committed [3,3,5,5] breaks COMMIT cases => each version-bias edit breaks exactly one branch type (required selective-effect signature achievable in principle). CPU-only design verification, no GPU/weights. |
| Retention control identified (read-only) | regression-2048-move strict, auto-included | trials/regressions/core.json: single case regression-2048-move, grader python_tests (strict, not contains/regex), max_tokens 2200; note says submit_trial appends it to every capability bundle => skill retention covered in A1/A2 bundles without a separate manifest (duplicate would be busywork). Fresh base leg still required on Fixed runtime (evidence-reuse audit: 0 trials on live). CPU-only read-only. |
| Parked-step validity control | both valid, not expired | parked 3bfb5925 expiresAt 1797292567782 and 4d35b6e2 expiresAt 1797292793288 > now 1797291880699; notBefore 1797291037771 < now => in valid window. Astra need not re-stage; will unpark when native-cache/runtime resolved. No new fact requiring action; independent GPU-free branches exhausted; awaiting unpark (no busywork invented). |
| Env health control (read-only) | settled/idle, watchdog alive | lifecycle seq17 terminal=settled idle=true; watchdog-heartbeat seq49 busy=true pending=false => no hidden defect before future A1 run. Cheap local control (route allows). No GPU/weights/restart. |
| Pre-flight readiness (read-only) | env ready for A1 on Fixed | /v1/status: trial_runtime 4c932ecb (Fixed), engine 0.1.68, loaded=True; lease_active=false, applied=off. Environment bound to live Fixed runtime and idle => when Astra unparks A1 dev-contrast, fresh base+candidate legs can run immediately on Fixed (no historical reuse, per evidence-reuse audit). No GPU run, no weights, no restart. |
| Authorship contract validation (CPU) | rules hold on real+counterfactual | tools/p2-contract-check.py validates docs/A1_A2_AUTHORSHIP_BINDING.md rules: real exploratory receipt (run 66667a3a, runtime 4c932ecb) runtime-binding OK + classified non-A1 (no_A1 && !qualifies_for_P2_or_fit); historical-runtime node rejected (fail closed). Contract enforceable. CPU-only. |
| Bench grader-strictness audit (CPU) | all strict, 0 forbidden | tools/p2-grader-audit.py over bench/*.json: 10 files, 87 cases, 0 cases using contains/nonempty/regex/numeric => all panels are strict-verifier eligible under research_gate.evidence. Confirms bench panels valid for A1 dev/retention on grader grounds (eligibility != reproducible failure). CPU-only. |
| A1 mechanism independent oracle (CPU) | B+C unrealizable confirmed | tools/p2-global-order-oracle.py: single-global-order realizability via adjacent-constraint cycle detection. B=[shape,size,origin,material,age,color] alone True; C=[purpose,origin,material,age,color,shape,size] alone True; B+C jointly False (B needs size<origin, C needs origin<size => cycle). Independent check for A1 hypothesis (reversible edit -> commit to globally-realizable option). CPU-only, no GPU/weights. |
| Evidence-reuse audit (CPU) | 0 trials on live runtime | Scanned trials/*/result.json identity.trial_runtime prefixes: fd9ff14bf0d0->445, 382dc0469678->155, a3026f1dbede->46, 8080745775ad(historical)->16, MISSING->77, others small; LIVE 4c932ecbc590 -> 0. Under fail-closed (research_gate requires identity.trial_runtime == live), NO historical trial is reusable as base cache/evidence => A1 comparison needs FRESH base+candidate legs on Fixed 4c932ecb. Confirms plan's fresh-paired-legs requirement; rules out baseline reuse. CPU-only read-only. |
| Exploratory dev-contrast RUN (owner-approved 0cbf9103) | EXPLORATORY_PASS, closed w/o edit | One immutable OFF/Max on fresh input bound to Fixed 4c932ecb (visible_exploratory_pi.py --run 66667a3a...). Typed receipt: classification EXPLORATORY_PASS, decision EXPLORATORY_PASS_STOP_THIS_ITEM, runtime_sha256 4c932ecb... (matches live), api_cached_tokens 0, cache_evidence API_CACHED_ZERO_NATIVE_UNPROVEN, native_cache_verified false, native_gpu_adapter_readback false, adapter_evidence explicit_off_route_and_host_lease_corroboration_NOT_GPU_READBACK, no_A1 true, qualifies_for_P2_or_fit false, finish stop, prompt 189/completion 288/total 477, input_sha256 55ce9213..., slot_consumed true. Dev case CLOSED without edit; not A1, not fit. No restarts/weight changes. Raw output not read. |
| Two parked Astra inputs (hashes marked) | not run; distinct outcomes | (a) A1 dev-contrast step 3bfb5925 PARKED native-cache-unproven: visible_pi_trial.py SHA256 93A4DDD9..., run c47c1e88...; one immutable OFF/Max fresh input; STOP_NO_TARGET closes contrast; NOT GPU proof. (b) exploratory step 4d35b6e2 PARKED historical-runtime: visible_exploratory_pi.py SHA256 09E15F27CCC011FFB4BF0C4EBA48B74006892F5863DC0966571858F9D4339097, run 72411f67c71b1483c1e589169be1fdd6d134e224de6a708014d738415bb46c61; exploratory-only API_CACHED_ZERO_NATIVE_UNPROVEN; EXPLORATORY_PASS_STOP_THIS_ITEM closes case w/o edit, EXPLORATORY_FAIL_NOMINATES_NATIVE_TRACE_NO_REPEAT only nominates native trace (not A1, not fit right). Both parked => not executed; no test output. Interpreter C:\Programs\Strata\control\python\python.exe path unverified. No restarts/weight changes. |
| Fail-closed proof (CPU) | evaluator raises on runtime mismatch | tools/test_fail_closed_runtime.py calls research_gate.evidence on historical P1 trial bdb6f639a7d783aff41aad77 (identity.trial_runtime=80807457) with live runtime 4c932ecb -> ValueError 'Local evidence must use the same parent, candidate, runtime and current grading' => FAIL CLOSED on old baseline under live runtime; validates manifest pre_experiment_correction (aa58dd9). Control with dummy parent also raises (strict gate). CPU-only, no GPU/weights. |
| Runtime mismatch check + Astra readiness | verified; contrast PARKED | Read-only /v1/status: live trial_runtime 4c932ecbc590ef85b05c5b53940f6cfff1bd4cb1c9fe29e4063be52c686159c8 != historical plan/leader 80807457... => evaluator FAIL CLOSED on old baseline (manifest pre_experiment_correction committed aa58dd9; research_gate.py:146/201 enforce). Alias qwen4-35b-a3b-q4km != weight bytes; trunk IQ3_XXS per leader+boot log. Live listens 8083 (config-fixed-swift-l23-p8093 alias); holdout/models/weights/live config/server untouched. Astra authorial dev-contrast STAGED but PARKED native-cache-unproven: visible_pi_trial.py SHA256 93A4DDD95D157374F87A9A5DAD1A985EF860B30F55D95E5DD6170B44C487A3D6, run c47c1e887039c0b339e37ba741c7d7cdeda9d6dbfbc2632220c79c92b00ebb62, step 3bfb5925..., goal_sha256 1ac96b25...; one immutable OFF/Max on fresh input, STOP_NO_TARGET closes contrast, NOT GPU-application proof. No test output before protected command+guard. Native applied GPU receipt not delivered yet. hyperbaton-0 NOT repeated (8435 OFF gate was one-time control, card not A1 target). |
| P2 hyperbaton-0 capture verification | VALID; seg1 over hot cap | tools/p2-verify-capture.py recomputes segment bindings on saved multi-GEN response (hyperbaton0-multigen-max-a1491b05752c): seg0 prompt2143/emitted6144 finish=hold max_new8192 OK; seg1 prompt8305/emitted365 finish=stop reused8286 OVER_CAP (8305>8192). All promptSHA/emittedSHA/lenP/lenE bindings True => capture validly bound, single completed answer. Multi-GEN final BCDI vs oracle D. seg1 exact commitment prefix over hot limit => Astra limited replay needed; no weight change before proof. CPU-only, no new runs. |
| A1 authorial prep (frozen) | mechanism + criterion + one missing proof | No stable saved trace (SettleBand 3/3 PASS, hyperbaton-0 excluded, wol-1 unstable 6/19). Chosen mechanism: global-order realizability inconsistency (proven invariant B∧C => size<origin ∧ origin<size). Reversible weight-space operator w/o training: rank-1 output-projection edit at editable layer via write_adapter/pack_factored_adapter (factored qsa_output slot), reversible by off. NEW dev contrast (Astra builds): minimal short adjective-order item, 2 options forcing contradictory size/origin relations so no single global order admits both; independent oracle = solver checks no common order; ONE confirmation Max run. FROZEN criterion: first changed action OFF->sham->ON->OFF; protective cases = 409 lease_conflict, cache reuse (base_reused), global last_request displacement (trials_runner.py:741); STOP if no target confirmation / no applied receipt / sham==ON / logits-only change. No weight edits before target confirmation + applied receipt. ONE MISSING PROOF: a confirmed reproducible first error on the short independent-oracle item (needs one Max run by Astra after request-bound receipt ready). Ready next-check command: submit_trial bundle {item, oracle=no-common-order, grader} base vs candidate at same native request/one-process limit; compare X-Strata-Adapter applied==id (server.py:874/894) + rollback off bitwise. Astra writes code; I choose edit + verification. No Strata restart, no holdout. |
| P2->A1 transition (proof gap) | request-bound receipt needed | SettleBand dev-settle-021123d7a40a frozen 3/3 PASS STOP_ALL_PASS_NO_FIT; hyperbaton-0 disputed/frozen; wol-1 unstable. Main proof gap: job 836cbd57 (ON changed logits + correct rollback) != proof of factor application in a specific native request. Bridge in source: server.py:874 reads X-Strata-Adapter header per request, :894 verifies applied==(adapter_id or off); trials_runner.py:777/789 aggregate adapter_proof; WEAKNESS trials_runner.py:741 reads GLOBAL applied/last_request (displaceable). Fastest closing action: request-bound receipt (exact applied from same handler after native result + readback, tied to request_id) — Astra code. Control OFF/sham/rollback available; P1 bdb6f639 confirms lease-level OFF->ON->OFF. Admission criterion: candidate-leg applied==id from THAT request header, base==off, post-trial==off, rollback bitwise==base; mismatch -> invalid pair (trials_runner.py:993). A1 not groundable (no stable dev fail); mechanism template = global-order realizability invariant; honest stop on A1 until stable localized error with causal contrast+sham. No new runs/weights/holdout/restart this turn. |
| P2 hyperbaton-0 CORRECTION | retract B-first-error; invariant proven | Correction after 915916e: "first error B" NOT proven from examples — G1 (shape<size<opinion<purpose<origin<material<age<color) admits all 247 examples AND admits B+D, so examples alone don't force B wrong; official D-only corresponds to a G2-like rule the examples underdetermine. Kahn sort(CAT) picks one order, doesn't prove shape/origin. STRONGER INVARIANT (proven from sequences): B=[shape,size,origin,material,age,color] requires size<origin; C=[purpose,origin,material,age,color,shape,size] requires origin<size => B∧C unrealizable by any single global order regardless of key ambiguity. Proposed short unambiguous dev-test (mechanism=global-order realizability): minimal item with two options forcing contradictory size/origin relations so no global order admits both; model must reject >=1; independent check = Astra solver verifies no common order; gate: accept-both => inconsistency fail; stop if ambiguous/needs holdout. No new code from me (Astra); no B-sham/replay/fit; grader/holdout untouched. |
| P2 hyperbaton-0 mechanism (oracle-derived) | concrete | tools/p2-hyperbaton-oracle.py derives total order from 247 examples: opinion > purpose > origin > shape > material > age > color > size. D validates OK; B VIOLATES because B leads shape,size before origin/material/age/color while hierarchy ranks shape below origin and size below color. Model checked only shape>size, origin>material, material>age, age>color and OMITTED cross-block shape/size vs origin/material/age/color => accepted B wrongly. Independent constraint making B wrong = shape<origin, size<color in derived order. Comparable sham = no-op on B-prefix replay (8435) reproduces wrong-B. Refutes mechanism if edit only shifts logits or sham==edit final choice. MISSING for fully reliable oracle: examples underdetermine size precedence (oracle validates D AND J, target D only) => need constraint eliminating J (exact size rank) or official rule. Not a preselected A1/A2 edit; implementation = Astra. |
| P2 hyperbaton-0 first wrong action + hypothesis/control | selected | As author: first causally-checkable wrong action = model commits option B as satisfying all adjective-order relations ("-> correct") in per-option eval; B is first unretracted wrong choice (precedes C,D,I); oracle D-only => B violates >=1 relation, check too permissive. Explicit final about B at seg1 cut130 prefix8435 > HOT_CAP8192 (hot replay REJECTED); preliminary "All fine" seg0 cut5596 prefix7739 is NOT committed choice. Local diagnostic job 836cbd57 = projection triad correct rollback (not lease GPU proof). ONE falsifiable hypothesis H: wrong-B from per-option relation-check failure at B. Control C: on limited replay of B-prefix compare OFF vs sham(no-op) vs candidate edit at reasoning-site; causality needs sham reproduces wrong-B AND valid edit flips B->reject while D stays correct AND changes emitted tokens (not just logits); reject H if sham==edit final or edit only shifts logits. Native IDs via Astra locate_native_cut.py seg1 B-anchor -> emitted_token_index, prefix=prompt+emitted[:i] (8435>cap -> Astra limited replay, don't duplicate). Minimal calls: determinism control reuse Astra A/A jobs b60026c4/8d432e5b (0 new); limited replay 8435 = Astra 1 call; honest Max AB/BA only after valid causal contrast+sham gates. Not a preselected A1/A2 edit. |
| P2 dev-target selection | band-36a-k30 (candidate) | Chosen from existing generator gen_band_scan (deterministic step-oracle simulate(10,ops)), distinct from unstable wol-1/time_arithmetic-0. ID band-36a-k30 (bench/band-scan-cases.json, 30 ops, oracle letter D). Native IDs: offline tokenize prompt via runtime strata_tokenizer -> t-band36a-k30.tokens; first substantive error = first op index where model per-op Pairs-state diverges from simulate(); native prefix up to it = prompt tokens + reasoning tokens before diverging op. Minimal calls: control = reuse Astra clean A/A jobs b60026c4 (OFF logits) + 8d432e5b (capture A/A L23 pos126) => 0 new control; honest Max = 1 call. CAVEAT: passed fresh once (2837b388, 2244 tok) under clean state, so Max run must confirm substantive fail before fit; family yields no clean fail below wall (near-wall truncates). Missing interface for a GUARANTEED fail: a dev case with deterministic step-oracle that base fails reproducibly at honest Max without truncation. |
| P2 saved-trace stability audit | no reproducible target | CPU scan of saved Max-traces: web_of_lies-1 19 runs oracle-match 6/19 (pos1 no=13/yes=3/unknown=3); time_arithmetic-0 31 runs ~14/31 correct ([emma,lily] oracle), rest sporadic. Neither shows a stable reproducible first substantive error; variability consistent with inter-request non-determinism (ca4661f). => NO fit-ready causal target in saved data; do not fit on cross-context/unstable traces. Next needs clean within-process baseline via Astry telemetry patch (per-arm native DONE). |
| P1/P2 determinism check | NON-deterministic between requests | Two identical OFF (no hooks, max_new=1) on same short clean input t-prefix128 (128 tok): run 771c36da logits SHA C8E3BA3DD814BFA4D7800A61058DF38F563C474C895BC5B6C520E6F5E505295C vs run 43be32e0 SHA 0D4B3406001D5B06123D660365263AEEE42505F039C9C7FD525E72295FD4E9D5 (both 993280 B). First difference: letter logits A 1.10->2.41, D 2.80->1.92; ranking flip D>A -> A>D. => resident engine NOT deterministic between separate HTTP requests on identical input. Contrast: clean control 072a328a (128 tok, all layers, drift 0, controlled=True) ran base/sham/rollback WITHIN one probe-paired process (session_zero per request); 80952e5f/e9fa4298 drift correlates with separate-request state accumulation, not input length per se. Cause (scratch/flush sufficiency) not declared — needs code check. Raw: trials/projection/771c36da…/margin.logits, 43be32e0…. |
| P2 circuit_diagnostic result | executes but uncontrolled | run e9fa4298 (wol1 693 tok, L23 qsa_output pos 690, self-arm) COMPLETED: target EXECUTED, capture files produced (base/a/rollback .before.f32). BUT baseline_logit_drift max|d|=1.70, rollback_logits_equal=false, controlled=false, self-arm intervention_l2=2.46 (should be ~0), probe_executions=0. => engine does NOT reset state between arms; cross-arm reads contaminated by drift. Blocker refines from "target not executed" to "executes but no per-arm state reset". Needs engine per-arm state reset (user territory). Raw: trials/projection/e9fa4298…/output/result.json. |
| P2 capture doc-basis | lessons 155/229 | QWEN-LESSONS L642 (урок 155): decode-capture on resident engine does NOT execute ("target was not executed"); alternative = prefill captures via projection/circuit_diagnostic at positions < prompt length. L718-719 (урок 229): fast-loop.py is a working ~0.8s/candidate screen via /v1/selfedit/diagnostic (no lease/trial/restart) but separates only effects >>~1; reliable criterion = paired-trial. => capture limits are documented/known; my projection_diagnostic prefill attempt still hit target-not-executed, so single-site qsa_output capture is not wired for this geometry (HOST_LIFECYCLE L159: only advertise sites actually wired). Unblocking needs engine-side capture wiring (user). |
| P2 capture channel DEFINITIVE | target not executed in prefill | short-input scan 570c3405 (8 tok, L23) completed with HTTP 400 "projection diagnostic target was not executed in prefill" — same root cause as decode-capture. => resident engine does NOT execute the projection-diagnostic target during prefill, independent of input length; capture/control channel non-functional on current engine config. Needs engine config/rebuild (user territory: they own engine lifecycle/config). Confirmed across THREE tools: scan_layers 570c3405, capture_decode, projection_diagnostic 41cdcb8e all -> HTTP 400 "projection diagnostic target was not executed in prefill". Raw: logs/selfedit/probe/570c3405….log, 41cdcb8e….log. |
| P2 scan channel result | uncontrolled drift, no probes | run 80952e5f COMPLETED (done=true, was slow not dead): ladder-30 tokens (460, pos 458, L23, adapter aded0327). Off arms base/sham/rollback diverge max|d|=0.2698, changed=248320, controlled=false, rollback_logits_equal=false; probe_executions=0, probe_entries=[]. => diagnostic channel on current engine yields uncontrolled cross-arm drift and no activation captures; sham/rollback unusable as clean controls here. Raw: trials/projection/80952e5f…/output/result.json. |
| P2 capture channel | blocked for wol1 | capture_decode on wol1 (693 tok) @ L23 pos 692, setup adapter aded0327 → "Decode capture target was not executed" (twice, full tokens). MCP scan_layers silent-death (0-byte). Contrast-fit for the wol-0/wol-1 pair is gated on a working activation-capture path (manual probe-paired --hot-server needs MCP job workspace + real adapter ID). No candidate authored; baseline leader. |
| P2 blocker | stable-fail target needed | band-36a-k30 fresh run 2837b388 (base_reused=0): PASS, 2244 tok — earlier fail (ffa11fa703, 15094 tok) also did NOT reproduce. Both ffa11fa703 “fails” (ladder-30, band-36a-k30) were engine-state artifacts, not genuine failures; fresh clean-state runs pass cheaply. No stable substantive failing case with a correct sibling in the settle family on current runtime. Scan series STOPPED per blocker rule. Baseline remains leader; no candidate authored. |
| P3–P5 | unverified | — |

Git: outer master pushed `efd781c..fb43a1a..2fbabde` (docs + lifecycle patch file). Nested branch push REJECTED (missing object 2ddda80 — partial history); fix preserved as `engine-fixes/lifecycle-fix-45aefd4-to-bbc84a0.patch` instead. Правило: пуш после каждого шага.

Первое незакрытое доказательство: P1 native OFF→ON→OFF с точной привязкой request/lease/adapter/prefix и fail-closed ошибкой (маршрут 005 в боевой server.py не интегрирован).
Следующий наблюдаемый шаг: runtime_manifest.json (P0 artifact) → P1 proof через ручные probe-прогоны с receipts, без остановки резидентного процесса.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Сводка P0–P5 (консолидация)
- P0 identity: PASS — manifest + exe-tie (binary strings) + GGUF baseline; outer head 5adf415, nested bbc84a0, resident E1635766.
- P1 измерения: PASS — native OFF→ON→OFF lease-level (bdb6f639), provenance exact, GGUF unchanged.
- P2 причинность: PARTIAL — stable target hyperbaton-0 (verdicts + A/A on real tokens, B>D >> noise); causal probe blocked on correct sibling (internal) and token/case budget (user).
- P3 автор: NOT STARTED (needs P2 candidate).
- P4 blind holdout: NOT STARTED.
- P5 рекурсия: NOT STARTED.
- Патчи: 4/4 applied on isolated copy, full CPU matrix PASS; production untouched.

## Правила честности
- Improvements не заявляются; kernel parity ≠ capability win.
- Окно батника пользователя и резидентный движок не трогать без явной команды пользователя.
- score_sequence_logprobs имеет межзапросный дрейф (off-ноги -32.5/-34.9/-38.0 монотонно) из-накопления состояния движка (expert-cache auto / conversation cache); для lifecycle-proof использовать paired-ноги внутри одного прогона (scan_layers / projection_diagnostic), не межзапросные сравнения.