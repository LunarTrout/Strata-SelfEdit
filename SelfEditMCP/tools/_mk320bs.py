import pathlib
pathlib.Path('trials/logic-fork/traj320_budget_sufficiency.md').write_text("""# TRAJ-320 — критерий стал достижим: оба failed теперь реальные, не артефакт

`1b538e5f923e6ef1ec491bf2` (адаптер `68a24456` = QSA L19 compile + GDN L22 multistep, wall 4000 / max_steps 3): partial (`token budget exhausted: 45567/40000`), pairs=2 both_failed, ctl-нога не оценена.

Разбор ног (`traj320_legs_1b538e5f.json`) — впервые все ноги дописали харнесс и дошли до суждения:
| нога | шагов | tok | reasoning | прогон харнесса |
|---|---|---|---|---|
| obs base | 2 | 4000 | 2283 | exit 1 — gold-борд |
| obs candidate | 3 | 3828 | 2398 | exit 1 — gold ('right', борды) |
| int base | 3 | 3896 | 2431 | exit 1 — ('left', 40 vs 32) |
| int candidate | 3 | 4000 | 2225 | exit 1 — ('right', 40 vs 36) |
| ctl base | 3 | 4000 | 2737 | SyntaxError |

Выводы (новые):
1. При wall 4000 / 3 шага критерий **достижим**: truncation-артефакт снят, оба failed теперь объяснимы арифметикой hand-gold и одним SyntaxError, а не обрезанием. Значит предыдущие три прогона действительно были артефактами бюджета/шагов.
2. Композиция cross-class на новой паре сайтов так же не флипает вердикт: ошибки base и candidate одного класса (неправильно просчитанные суммы слияний), разница reasoning 2225–2737 без систематического знака.
3. **Несогласованность метрики**: сумма completion-токенов ног = 19724, а `tokens_spent` reported = 45567 (и в `10706d26` было 45849 при `partial=false`). Значит `tokens_spent`/stop_reason не são mea of leg completion и не могут использоваться как бюджетный гейт в выводах.
""",encoding='utf-8')
print('ok')
