from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 33: позиция и граница шага — ключ предсказуемости, но не наша форма (2026-12-13)

Источники: PIXEL (2510.10205) position-wise injection с exact estimated levels и subspace calibration; «Right Token, Right Time» (2611.18274) per-token allocation под фиксированным бюджетом, trajectory-aware gating; RankGuide (2604.16694) инъекция на границах шагов reasoning; ReflCtrl (2512.13979); Fixed-SAE RL track (2609.15064): при α=10 strict accuracy 0.050→0.192 и tag-rate 0.092→0.600, **random-direction steering не даёт пика**.

**Факты:**
1. Применение steering **на каждом токене** — blunt instrument: сдвигает распределение от training distribution и erodes fluency; **выбор позиции/момента — decisive axis** (PIXEL, Right Token Right Time).
2. Инъекция **только на границах шагов** сохраняет локальную беглость при влиянии на high-level reasoning (RankGuide) → прямой аналог наших «петель» и verbosity.
3. Symmetry-контроль подтверждён эмпирически: random direction не воспроизводит пик dose-response → наши size-matched controls должны включать этот тест.

**Наше ограничение:** weight-правка действует **на всех позициях** сразу; position-selective injection требует runtime-гэйт по токенам/шагам, чего в factored slots нет. Значит либо (a) принимать диффузный эффект и компенсировать дозой/KL, либо (b) использовать capture/donor patching на выбранных позициях (требуется движок на другом слое — внешний шаг).

**Вывод:** предсказуемость нашей формы ограничена diffuseness; поэтому критический фильтр — dose/KL guard и movability, а не позиция.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))