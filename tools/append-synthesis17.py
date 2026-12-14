from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 17: per-input выбор слоя и корректный рецепт direction (2026-12-13)

Источники: Gadgil et al. «Where to Steer» (2026.emnlp-main.1790); Vdmrl/Hybrid-Steering; `amildravid4292/reason-math-correctness` (12,976 rank-1 LoRA на correct-vs-wrong MATH решениях); COMPASS v2 (2610.07469).

1. **Fixed layer проигрывает per-input.** Input-dependent layer selection даёт **+55% steerability** (Llama-2-7B) и **+86%** (вторая модель) против фиксированного слоя на 13 датасетах → наш свип по фиксированным слоям структурно обречён быть flat; нужен **route_select**-подобный шаг: для каждого промпта мерить cos/gain/leave-one-out z по слоям и выбирать слот per-case, а не один слой на все.
2. **Гибридные модели steering через GDN state существуют** (Vdmrl/Hybrid-Steering: direction = mean(target − source), scale со знаком) — но это правка состояния, а наша topology даёт только `ssm_out` read-out; аналог our factored slots.
3. **Correctness-direction рецепт:** собрать много rank-1 контрастов (у них 12,976), агрегировать (PCA pc1), проверить **ablation collapse (62→5)**, **amplification gain (→77)** и **matched-KL null control**. Ключ: направление валидируется симметрично (оба знака), иначе нельзя отличить эффект от шума.
4. **Теоретическая база:** оптимимальное направление минимизирует forward KL между corrected и target distributions = разность ожидаемых активаций correct/incorrect → DiM по **ожидаемым** активациям на большом наборе, не на 1–2 парах.

**Мост к нашим инструментам:** `route_select` (per-prompt слот), `answer_margin` (дешёвый гейт), `scan_layers` (сдвиги), а валидация — симметричный ablation/amplification с matched-KL.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))