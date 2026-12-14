# Unified system: research → method → fast iteration (сведено 2026-12-15)

Единая система из всех ресёрчей и уроков 1–246 + свежие веб-источники. Цель: измеримый
перенос в веса на новых независимых задачах при равном бюджете; быстрые итерации без
рестарта сервера.

## A. Что опубликовано (ресёрч этого окна)
- **Magnitude ≠ effect.** «Larger activation differences between pos/neg examples do not
  translate to better steering… near-zero effect sizes» — arXiv 2511.18284 (multi-behavior).
  Совпадает с нашим dose-map (уроки 231–234): доза не рычаг.
- **Обобщение SV слабое.** Steering off Course (ACL 2025, 2504.04635): FVs/TVs не
  обобщаются; recover 5-shot только в 20% комбинаций. Analyzing Generalization of SVs
  (2407.12404): «generalise reasonably well but not perfectly», зависит от dataset и
  похожести поведения source/target. Совпадает: cross-task transfer не выжил (245/246).
- **Capability frontier обязателен.** CAA может degrade unrelated capabilities
  (2611.06001); у нас harm-гейт это формализовал (уроки 72, 84).
- **α выбирается один раз на held-out calibration** и фиксируется (FaithSteer-BENCH,
  2603.18329). У нас dev-набор 6,16,18,20,22,34 запрещён для подбора → α=1 по умолчанию,
  свип только на train-части.
- **Есть класс позитивных behaviors:** tool calling «linearly readable and steerable»
  (2605.07990): cosine readout 61–82% против generation 2–10%. TTA-steer (ToA) — одна
  директория управляет выбором think/act. Вывод: переносимые steering-эффекты живут там,
  где у поведения есть ЯРККИЙ линейный сигнатур (решение/выбор операции), а не в general
  reasoning. Это согласуется с LOGIC-FORK: выбор операции vs исполнение.
- CoT-векторы (2409.14026) и Reasoning Vectors (2509.01363): transfer между моделями
  через task arithmetic, но это weight-space, не our editable projection.

## B. Единый конвейер (все стадии с ценой)
1. **Grounded пары**: win/loss ноги paired-trial на контрастном кейсе (capture enabled).
   Цена: GPU-триал (~70–120 c). Без captures — probe_activations на текстах-leg'ов.
2. **Direction**: make_direction / mean_contrast / build_projection_program(fit) → pack.
   Цена: секунды, без GPU.
3. **Fast-screen** (без рестарта): resident engine L23, один prefill на кандидата,
   exact-string scoring gold vs base (tools/fast-loop.py). Цена: 0.89 c на 513 токенов.
   **Измеренный шум скрининга (урок 249)**: pair17-success, l19-gentle, 3 идентичных
   прогонов → delta_yes 0.123/0.084/0.284, delta_no 0.013/−0.246/−0.917, base margin
   1.03/1.09/0.40 ⇒ одно-прогонные дельты НЕвалидны; нужно ≥3 повторов и порог ~0.6.
4. **Controls до counted-триала**: null-edit, random равной нормы, sign-flip, harm на
   base-pass кейсах (truncation-guard). Всё это измерено и работает как отсев.
5. **Counted paired-trial** (submit_trial, baseline reuse): 3 кейса ~70–80 s; 5 кейсов
   ~152 s. Вердикты сравнивать только внутри одного триала (урок 83).

## C. Что закрыто измеренно (не повторять)
- Dose/alpha-свайп: закрыт аналитически (predict_shift_table max shift 1.1249 < band).
- Fit на снапшотах ≠ steering: fit err 0.76–0.81 на lefts 2048/rights 4096.
- произвольный pos/neg CAA = дестабилизация (239); grounded CAA = эффект без улучшения
  (242–244); cross-task winner не переносится (245–246).
- intervention-армы sham/rollback сигнала не дают; MoE router канал — нет (урок 124).
- quick_eval/bench_measure для кандидатов запрещены protocol'ом окна.

## D. Итог по завершённым триалам (это окно)
Все 21 + новый counted-триал **1479c10d** (адаптер 87735e7d, grounded CAA L23,
diff_norm 0.849): **0 wins**; 1479c10d = 3/3 both_failed (67.5 с) ⇒ CAA-ветка из
answer-строк исчерпана (уроки 239, 242–244, 253). 11 failed (both_failed 3–6), 10 invalid на preflight-гейтах
(harm «change mechanism not dose», exhaustive projector, Diagnostic branch exhausted,
runtime/trunk mismatch). Base уже давал правильные ответы там, где вердикт fail
(grader/format-артефакты, урок 246). ⇒ Ни один hand-built путь не даёт transferable
improvement; это совпадает с негативным консенсусом ресёрча (A) для general reasoning.

## E. Проверено и уточнено (уроки 248–253)
- **Cue-манипуляции на 182 не работают** (урок 248): навязанный выбор операции ломает
  формат, inconsistency не лечится; путь требует hidden-state пар на общем префиксе.
- **Шум скрининга измерен** (уроки 249–251): null-контроль base spread 0.30/0.68 логита,
  одно-прогонные дельты невалидны ⇒ порог различимости ≥0.7, ≥3 повторов; пакетный
  скрининг 4 proposals гейт не прошёл (урок 250) — counted-триалы не тратились зря.
- **submit_trial грабли** (урок 253): inline-бандл требует held_out + experiment.source_family
  + matching local_trial; manifest_ref без experiment — штатный путь кандидата.

## E2. Закрытие (уроки 254–256)
- fork_workspace_trial на capture-enabled триале 54d10c9b заблокирован parent-гейтом
  («parent_id differs…» при любом адаптере); контраст bare-vs-adapter на общем префиксе
  недостижим — в инвентаре нет триала с candidate-ногой, отличающейся вердиктом от base.
- Все источники grounded-скрытых состояний для direction закрыты protocol'ом; класс
  projection-steering исчерпан: 22 counted-триала / 0 wins, порог различимости ≥0.7
  измерен null-контролем. Это согласуется с ресёрчем (magnitude≠effect; SV не обобщаются
  на general reasoning).

## E3. Финальное закрытие (уроки 258–262)
- Контрольные плечи CAA `87735e7d` (real/flip/random, 3 повтора): stable_sign False
  везде, |Δ| ≤0.404 <0.7 ⇒ эффект эквивалентен random (урок 259).
- Инвентарь: 51 неиспользованных rank-1 адаптеров; точечный скрин топа (f3e58e6b L3 α=20,
  batch 4def4bf3/032c1194/a6d3b7e1) — дельты ±0.2–0.7, знак плавает, random часто ≥ real
  ⇒ пул sub-noise (уроки 260–261); пакетный скрин нерационален (~7–8 с/прогон, урок 258).
- Базовая нога stable-fail (`20c19e16`, кэш): 3/3 fail, multistep обрыв на wall 2048 ⇒
  часть провалов бюджет-артефакт (урок 262).
- Итог: класс direction-правок закрыт во всех типах слотов и источников; единственное
  открытое направление — кейс с proven-fail не из-за truncation + адаптер с эффектом >0.7,
  в текущем инвентаре отсутствует.

## F. Правила честности
- Не заявлять improvement без counted-подтверждения на свежих кейсах.
- External ledger 8/9 vs 2/9 — не RSI. Dev-набор не подбирать. Target генератору не давать.
- Менять механизм/измерение при нуле сигнала, не дозу.