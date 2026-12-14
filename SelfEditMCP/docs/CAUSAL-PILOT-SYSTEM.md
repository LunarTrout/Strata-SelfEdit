# Causal pilot: consolidated system (measurements only)

All numbers below were measured in this window; nothing is assumed.

## 1. Iteration loop (fastest verified)
`bench_measure` on 2 official cases, effort off: 8–24 s per iteration
(`trials/harness/*-noise-base-off.json`, `cand-fast-2case.json`, `dose005-2case.json`).
`quick_eval` costs 50–150 s and adds its own truncated base leg — use it only for cross-checks.

## 2. Noise floors (must be exceeded before any claim)
- Hot diagnostics, identical input (prefix 1658, position 1600): repeat max|d| **3.6082** (sham) / **3.5196** (rollback).
- Per-site repeat noise l2 (32 sites): L0–L6 **0.0000**, median **0.6047**, L29 **5.4817**.
- Logit margin across identical prefills: spread **0.3165**.
- Probe means: repeat difference **0.006** (0.09%).
- Adapter contributions measured: rank-1 alpha=1 **0.0360**, alpha=2 **0.0719**, alpha=-4 **0.14388**, alpha=-8 **0.28775** (linear in dose).

## 3. Non-determinism of the model itself
Same prompt, temperature 0, max effort: one leg **fail** (completion 2912, reasoning 2445), another non-cached leg **pass** (2144 / 1576).
Counted cache is keyed by case_key, not bundle_sha (replica returned base_reused=1, tokens_spent 0).
Verdicts of one case drift across runs (`disambiguation_qa-0`: 4 win / 3 loss / 3 tie / 2 both_failed over 12 repeats).

## 4. What interventions actually do
Three different mechanisms plus an equal-power random control produced the same picture:
answer shifts or budget consumption, never a fix.
- Deterministic base-fail class (`time_arithmetic-0`, `web_of_lies-1`): all three edits → pass 0 / fail 2 with finish=length at 1000/1200.
- Random direction of equal norm on a zero-noise site gave a wrong answer too ("Thought 4: 1", then "Yes").
⇒ effect is not specific to direction, layer pair, or dose.

## 4b. Constraints measured, not assumed
- Null-space steering (AlphaSteer/Nullify style): contrast norm **2.3200 → 2.3169**, i.e. the constraint removes **0.13%** — it is inactive here.
- Weight subspace: slice `blk.23.attn_output.weight` [256×512], Q5_K rms **0.033117**, top singular values **2.1339/2.0324/1.8917/1.8193/1.7688**; direction vs dominant rows cosine **0.0386**.
- Fast-loop reproducibility: same adapter, 3 runs on `word_sorting-0` → **«3», «3», «Thought 3»** (value stable, formatting varies) while base gives **«2»**; deterministic base-fail class stays identical across two base runs.

## 5. Gate (pre-run), implemented in tools/predict-gate.py
Reject unless contribution exceeds the local repeat noise, class difference exceeds within-class spread,
and at least 3 repeats agree on the answer value. Every candidate of this window was rejected; no `submit_trial` was sent.

## 6. Known blockers requiring engine configuration
- `projection_diagnostic` executes legs with selfedit=off (adapter not applied) → logit attribution impossible.
- `capture_decode` unavailable; `prefix_test` errors; f32 inputs absent (only u16, rms ~3e4) → offline fitting impossible.
- `journal_experiment` rejects new records ("Invalid record ID").
- Deterministic-fail class: three edits gave pass 0 / fail 2 with finish=length; three repeats of one edit produced three different truncated answers (base legs identical) ⇒ divergence rises under intervention.
- CoT-compression steering (`3a992ba0…`, alpha=1, diff 2.204913): pass 0 / fail 2, both finish=length ⇒ no compression, no fix.

## 7. Edits are applied, not drowned in quantization
Relative shift over 296 components: median **0.1426**, **123** above 0.20, **21** above 0.50; leaders `42aa24c2` (L35, 2.334), `6c92a606` (L15, 2.2349), `096ad1ec` (L7, 1.8644). Weight-slice rms of blk.23.attn_output.weight = **0.033117**, so edits exceed quantization noise by orders of magnitude — the observed answer shift is a distribution shift, not an unapplied edit.
- Frobenius cap 0.05 (`29202f72…`, engine layer 23): still shifts the counted answer ("8" vs target "2") ⇒ norm constraint is not a control.

## 8. Research parameters carried over (measured where possible)
- Null-space steering uses a structural hyperparameter p ∈ (0,1) (null-space ratio, arXiv 2605.01167 / Nullify EMNLP 2026.874); with our benign basis rank 4 the constraint removed only **0.13%** of the contrast norm (2.3200 → 2.3169), so p is inactive here and cannot be tuned meaningfully.
- Base stability measured: two base runs on `word_sorting-0` both return **«2»** ⇒ edit-induced shifts ("3", "Thought 3", "8") are attributable to intervention, not metric noise.
- Low-energy input subspace edit (7748488c, singular 0.145451): pass 1 / fail 2 on 3 official cases => no protection.
- Frobenius 0.005 (1cc72cb3): pass 2 / fail 1 -> no harmless dose threshold in the measured range.
- Sign flip at Frobenius 0.005 (ecffda4f): same count shift, losses 2 vs 1 => direction not causal.
- Cross-batch drift: same adapter+case gave "3" then "Thought 4: 1" x4 => verdicts not comparable across batches.
- Case-dependent reproducibility: counting answer stable ("3" x3), "unanswerable" verdict flips 2/3 vs 1/3 across batches.
- Random control equals measured direction: both give "3" x3 vs base "2" => shift is class-generic.
- Site search: blk.13 and blk.34 single-site at 0.05 both give "3" vs base "2" => no site preserves the answer.
- Site comparison on identical cases: blk.13-only pass 1 / fail 2, blk.23 cap 0.005 pass 2 / fail 1 => no site dominates harm.
- Per-case criterion (tools/per-case-diff.py): aggregate pass counts hide different errors; match is batch-dependent.
- No second independent sample on identical input: cache keyed by case_key; replica returned base_reused=1, tokens 0.


## Приращение: измеренная карта каналов (окно 67–91)
- Бюджет кейса — конфаундер: base на word_sorting-0 даёт «2» ok при max_tokens 700 и «3» fail при 4096 (Уроки 67, 68).
- Повторных независимых сэмплов на идентичном входе нет: кэш по case_key; дубликат submit_trial отклонён (70, 71).
- Promotion-нога перегенерирует base-ноги (generated 5 / reused 0 против baseline 1/4) ⇒ вердикты сравнивать только внутри одного триала (83).
- Preflight: legacy rank-1 → "Expansive projector"; повторный тот же proposal → "Diagnostic branch exhausted"; harm-адаптер → "Change mechanism, not dose" (72, 84).
- Формат-гейт решён: build_projection_program + pack_factored_adapter принимает скомпилованный proposal (5ffcb239), но эффект того же proposal нейтрален (wins 0 / ties 2 / BF 3).
- Пер-site порог: sham l2 от 9.2e-05 (L1) до 5.8334 (L29); donor-эффект на L4 = 11.8× drift scale, на L23 = 1.27× (87, 91).
- Fit-путь структурно закрыт: input-строки не захватываются ("No such artifact ... input.f32") для fit и analyze_projection_weights (88).
- answer_margin работает за секунды, но шум ≥ ~1.2 логита на идентичном входе (89, 90); ratio-гейт consistency-ratio.py отвергает оба измеренных класса до прогонов (75–78).


- Равномощный контроль обязателен и теперь измерен: на layer 4 (позиция 1100, вход 1199) контроль-строка другого слоя даёт effect.l2 8.8924 против содержательного донора 5.0340 → сдвиг генерический, правка отвергается до прогонов (урок 93).
- Per-site правило различимости: эффект признаётся только если выше шума своего слоя И больше равномощного контроля того же сайта; глобальный порог 3.6/1.75 заменён таблицей `trials/evolution/site-noise-table.json`.

- Cost of a counted 5-case paired trial measured at 21119 tokens / 152.2 s; neutral edits (0 wins, 0 losses) must be rejected pre-run.

- Fast-loop screening rule measured: identical adapter+input varied 55 vs 506 tokens (9x) and flipped the word_sorting verdict; require >=2 repeats and effects above that spread before any counted trial (lesson 98).
- Cost baseline for comparisons: counted 5-case paired trial = 21119 tokens / 152.2 s; neutral edits are rejected pre-run.

- Отсев до counted-триала теперь измерен и работает: per-site порог (`site-noise-table.json`), равномощный контроль того же сайта (L23 13.58 vs донор 4.63; L4 8.89 vs 5.03), ratio-consistency (`consistency-ratio.py`), exact-match стабильность (`answer-stability.py`, `screen-verdict.py`).
- Вердикт-level выигрыш не равен exact-match: `6bc3123c` дал ta-0 ok против base fail, но gain 0/0 и REJECT (урок 110).
- Повторы одного кейса не создают независимых base-ног (кэш case_key) → отсев использует разные кейсы (урок 109).
- Единогласных кейсов при >=3 триалах только 22: 19 tie, 1 both_failed (`linguini-0`), 2 win (`raven`, `river`) (урок 103).
- Быстрый контур `quick_eval` (4 кейса, ~37–40 s) заменяет ручной fastloop: три независимых инстанса (l13 `8c8d7e9c`, l23 0.02 `6bc3123c`, l23 0.005 `1cc72cb3`) дали один паттерн — wins 0 / losses 1 / ties 1 / both_failed 2.
- Механизм вреда измерен: обрыв длины ответа на кейсе, где base проходил (`word_sorting-0` 192→56/57/90, ratio 0.29–0.47) → loss; guard `truncation-guard.py` предсказывает это до counted-триала.
- Новые factored-инстансы возможны только на layer 23: `pack` с l36-gate отклонён («unique supported attention or GDN output tensor»), `build_projection_program` для blk.31 — «not compiled».
- Пять инстансов output-правки на layer 23 (Frobenius 0.05 / 0.02 / 0.005 / 0.001 и scale −1) дают один паттерн в quick_eval: wins 0, losses 1 (`word_sorting-0`, base passed → candidate failed), ties 1, both_failed 2; время 37.9–41.7 s.
- Доза и знак — не рычаги: ratio candidate/base на loss-кейсе 0.297 / 0.469 / 0.536 при разных нормах; канал закрыт по механизму, а не по дозе.
- Быстрый контур `quick_eval` (4 кейса, ~40 s) + `truncation-guard.py` теперь стандартный пред-прогонный отсев; counted-триалы тратятся только на кандидатов без truncation-flag.
- Шестой инстанс (`096ad1ec…`, blk.7 alpha 3) в свежем quick_eval дал тот же паттерн: wins 0 / losses 1 (`word_sorting-0`: base 192 «2» → candidate 292 «Final answer: 12») / ties 1 / BF 2, 39.2 s ⇒ ответ-produced-rate (0.529→0.765) не предсказал вердикт и отозван.
- Итог по механизму: все шесть output-side инстансов (0.05/0.02/0.005/0.001/−1 и blk.7 α=3) perturbing-нейтральны или вредны; новые factored-инстансы возможны только на layer 23, а fit/analyze требуют input-строк, которых захват не пишет.
- MoE-канал измерен причинно: donor-подмена строки роутера layer 23 меняет выбор экспертов (shared 8 → 3), но router_effect.l2 3.7921 не превосходит rollback-контроль 4.6343 при drift scale 9.2685 ⇒ сигнала нет (урок 124).
- Predictive accuracy ретроспективного предсказателя quick_eval = 35/33 (0.515) ⇒ порог ratio 0.6 недостаточен как гейт; требуется учёт кейсов без base_passed и обрыва по max_tokens (урок 123).
- Оракл: ~77% non-pass ног содержат gold-строку, поэтому loss-вердикты проверяются relaxed-extraction (word_sorting-0: base «2» против candidate «3» — потеря реальная).
- Шум quick_eval измерен: один и тот же `728a5e09…` (6 кейсов, off) дал 0 wins / 0 losses / 3 ties / 3 BF (53.5 s) и 0 / 1 / 2 / 3 (65.8 s); `word_sorting-0` сменил tie (200) на loss (69) ⇒ вердикт-метрика шумит минимум на один вердикт; требование — два совпадающих набора.
- Офлайн-таблица парных дельт (`paired-delta-table.py`) не предсказывает свежий прогон: исторический net +9 у лидера не воспроизвёлся.
- Три набора quick_eval одного `728a5e09…` (off, 6 кейсов) не совпали: 0/0/3/3 (53.5 s), 0/1/2/3 (65.8 s), 0/2/1/2 с early_stop_losses и verdict reject (51.7 s) ⇒ вердикт-метрика не различает правки; любые одно-прогонные conclusions отзываются.
- Практическое следствие: отсев по вердиктам требует либо непрерывной метрики выше измеренного шума (per-site l2, ratio-consistency), либо counted-триалов с ABBA-подтверждением; быстрые прогоны годятся только как генератор гипотез.

### Предсказание эффекта до прогонов (рабочий контур)

- Метрика: `tools/predict-edit-shift.py <proposal> <site.input.u16>` -> predicted_shift_l2 = |right·x| * ||left||; сравнивать с per-site шумом.
- Измеренные значения: word_sorting-0 **5.037763** (ratio 1.38 к шуму L23 3.646370), boolean_expressions-0 **2.454076** (ratio 0.67) на sham-fit `b7e73f6e…`/`7c8c33f5…`.
- Детерминизм подтверждён повторным fit (идентичные числа) => разброс принадлежит модели, а не измерителю; отсев по ratio < 1 экономит counted-прогон.
- Гейт `tools/fit-gate.py`: fit_relative_error ≤ 0.05, protected_shift_rms = 0, predicted_shift ≥ 1× шума сайта; проверено на `16e66d67…` (REJECT) и `b7e73f6e…` (PROMISING_NEEDS_SIGN_AND_CONTROL).

- Предикат покрывает ранг 1 и >1; валидация: предсказание 5.037763 против реализованного 5.088140 (~0.99%); ранг-2 `eac30ab0…` = 4.7789.

- Контроли до прогонов: random (0.095435, 52.8× слабее реального), sign-flip (та же величина 5.037763) — `tools/make-random-control-proposal.py`, `negate-b7e73f6e.json`.

- Полный конвейер отработан (fit → bound tensor → compose → pack → quick_eval): `c0cff4dd…` и sign-flip `d7aa1e07…` оба reject с losses 2 ⇒ метрика величины недостаточна, нужен измеренный harm-контроль на base-pass кейсах.

- Гейт теперь отвергает direção с predicted > шума сайта; проверено: 5.037763 → REJECT (совпало с losses 2), control 0.095435 → REJECT (нет fit err).

- Локальный критерий с измеренной воспроизводимостью: `answer_margin` (0.4354 / 0.4428, разность 0.0074); требует absolute tokens path и адаптер через `set_editor_adapter`.

- Контроль шума обязан включать нулевую правку (`7bfc535f…`): она даёт те же 2 losses, что fitted/sign-flip/random/L3 ⇒ вердикт quick_eval не evidence.
