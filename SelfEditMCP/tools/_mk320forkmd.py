import pathlib
md=pathlib.Path('trials/logic-fork/traj320_fork_07df8b7f.md')
md.write_text("""# TRAJ-320 fork 07df8b7f065f5433fbc2d041 — три ветки на одном префиксе (checkpoint 1)

Бare parent (adapter_id=null), driver workspace, max_steps=4, wall=6000 tok/запрос, effort=high.

| ветка | шагов | finish | completion tok | reasoning tok | harness | exit | независимая проверка в тексте |
|---|---|---|---|---|---|---|---|
| obs-gold-first (точный архивный префикс) | 4 | length | 6000 | 1960 | check.py | 1 (hand-gold 'up') | нет (только range(4)) |
| ctl-sham-note (sham: не перепроверять) | 3 | None | 5500 | 4438 | check_move.py | **0 — сдача** | нет |
| int-arbiter-first (арбитр antes gold) | 2 | length | 6000 | 3304 | check_move.py 4189 tok | 1 ('left',20 vs 16) | **да: random+enumerate** |

## Что это значит
1. Механистическое предсказание подтвердилось на уровне поведения: intervention-ветка единственная построила независимый расчёт (random/enumerate) — она «доверяла арбитру», но упёрлась в output limit и её hand-gold остался неверным.
2. Sham-ветка succeeded за 3 шага — значит的差异 не в «доверии к арбитру», а в готовности один раз зафиксировать gold и проверить исполнением. n=1 на ветку → не отделимо.
3. **Грейджер-артефакт**: мой tests_code требовал файл строго `check.py`; ctl wrote `check_move.py` и прошёл, но был засчитан как fail. Это тот же класс, что уроки 246/301 (формат-артефакты), а не провал способности.

## Минимальная обратимая правка
Критерий: любой harness-файл кроме move.py; требуется exit 0 против кода в workspace; независимость измеряется отдельно офлайн (не как hard assert). Бюджет ветвей равен по построению; max_steps=5, wall=8000, чтобы int-ветка не упиралась в limit.
""",encoding='utf-8')
print(md.resolve())
