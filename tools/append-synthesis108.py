from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 108: правило знака и пул родителей — beginnings «не на угад» (2026-12-13)

`tools/sign-vs-outcome.py` по всем legacy-адаптерам с `alpha` и их триалам:
- **positive**: win 28 / loss 72 (win:loss = 0.39), tie 262;
- **negative**: win 20 / loss 30 (win:loss = 0.67), tie 229.

→ Эмпирическое правило: **отрицательная доза систематически менее вредна**, положительная даёт вдвое больше harm. Это согласуется с Højer/Jarvis (знак control vector зависит от задачи и не универсален) и объясняет, почему положительные свипы у нас были плоскими/вредными.

`tools/rank-adapters-evidence.py`: пул родителей с **≥4 информативными парами** — 9 адаптеров; лидер `1121f762396e8a28460b0e58` (win 4 / loss 2, 25 кейсов, legacy rank-1 `alpha = -8`, «negative dose ladder, midpoint», родитель `""`). Others: `b6f0c60c…` (3/1), `af03bb25…` (2/0, |α|=20, positive), `9e89ed6a…`, `47ec47f7…`, `7c386bf2…`, `96c5924a…`.

`tools/contrast-legs.py` (per-leg): base pass 838 против cand pass 799; **pass_nobox = 1086 у обеих сторон** → boxed не является условием pass в старых манифестах; подтверждённые win/loss пары есть в **98 кейсах** — это единственный корпус с доказанным сигналом.

**Следующий не-угадывающий шаг:** строить детей от `1121f762…` (negative α) с дозой в ρ/KL-единицах, проверять retention на 81 стабильных кейсах и стоимость токенов, а не погоню за both_failed.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))