from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 10: калибровка дозы без подбора по вердиктам (2026-12-13)

Источники: `huggingface/peft` `tuners/activation_steering/calibration.py`; wassname `isokl_steering_calibration`; `how_to_calibrate_steering` gist; Joshi et al. (2506.12576); Thiergart et al. Activation Addition (2308.10248).

1. **PEFT-калибровка:** baseline forwards с отключённым адаптером, пулить L2 нормы потока по calibration токенам (исключая padding и первый valid token) → доза задаётся в единицах этой нормы. Это ровно то, что делает наш α безразмерным и переносимым между слоями.
2. **Iso-KL:** бисекция коэффициента так, чтобы 95-й перцентиль per-token `KL(steered||base)` = 1 nat на calibration prompt; тогда `alpha=1` означает «израсходован калиброванный бюджет». Это **прямая замена нашему дозовому свипу** и объяснение «вырожденной повторности»: одинаковый budget даёт сравнимые вмешательства между методами.
3. **Fair comparison:** нельзя сравнивать правку, применённую слабо, с сильно применённой — нужна единая единица (dose_unit) и заявленный бюджет.
4. **Контрастные пары:** строится из исторических логов как `<X+, X->` с одинаковым query/context (Fints 2510.27206); steerscope `contrast_sets.py` держит public canonical sets и holdout. → наши 1–2 пары надо заменять на десятки гетерогенных пар из существующих trials-архивов, fit по leave-one-out.

**Итог:** наш цикл должен калибровать дозу по iso-KL/норме потока, а не по вердикту; тогда «flats» становятся предсказуемыми, а не случайными.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))