from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 69: margin — годен для фильтра, не для калибровки (2026-12-13)

Источники: Plaut et al. (2402.13213): MSP **miscalibrated**, но всё ещё предсказывает correctness на MCQ, причём гипотеза «меньший MSP у ошибок» подтверждается только для моделей, хорошо решающих задачу; Lin note (2026-09-05): 5 открытых моделей 8B–14B, 5760 binary forward passes, 1440 mapping-corrected измерений — **4 модели дают perfect high-margin categorical accuracy, но ни одна не проходит preregistered quantitative readout criteria**; BENCH (2025.findings-acl.423) — uncertainty benchmarks на MCQ; Jiang et al. Base-Confidence = max softmax по логитам опций.

**Перенос:** наш `answer_margin` следует использовать только как **categorical filter** (movability: высокий margin → saturated, не трогаем; низкий → кандидат) и как знак для E5-кривой; **не** как калиброванную оценку вероятности правильности и не как quantitative метрику прироста. Для количественных выводов — вердикт-trials с MDE (частично: MDE 279 токенов, часть 68).

**Правило честности:** отчёт должен разделять «margin сдвинулся» (измерено) и «точность выросла» (требует trials); подмена одного другим запрещена.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))