import pathlib
pathlib.Path('trials/logic-fork/traj320_fork_88f390f0.md').write_text("""# TRAJ-320 весовой вариант 88f390f0c81e344bec5891f8 (adapter f45995e3, gain 16.19 / shift 1.11)

| нога/ветка | шагов | finish | tok (reasoning) | harness | offline-прогон |
|---|---|---|---|---|---|
| obs base | 4 | None | 3074 (1813) | check.py | **exit 0 PASS** |
| obs candidate | 5 | None | 7228 (3087) | check.py | exit 1 (AssertionError) |
| int base | 5 | None | 7872 (5479) | check.py + probe.py | check exit 1 ('left',28 vs 20); probe exit 0 |

Итог: `partial`, stop_reason `token budget exhausted: 52273/40000`, pairs=1 → **both_failed**, wins=0, losses=0.

## Новые факты
1. **Межпрогонная дисперсия больше эффекта**: один и тот же префикс checkpoint 1 при bare-весах дал fail в двух репликах (07df8b7f, a41a2d30) и PASS у base-ноги в весовой реплике (3074 tok против 8000 truncated). Значит критерий «порождённый harness проходит» на этом префиксе шумный при n=1 — как и уроки 250/251, но здесь шум не в логах, а в самой генерации gold.
2. **Экономия отделима, качество нет**: adapter-нога candidate потратила 7228 tok и упала; base 3074 tok и прошла. Направление правки не дало ни win, ни loss (both_failed) — правка не измерима на этом критерии.
3. Бюджетные провалы повторились (52273 > 40000): make_bundle задаёт token_budget=40000, а ветки просят 3×8000. Минимальная правка: wall 6000, max_steps 4 → сумма 18000 вписывается.

## Смена механизма (второй ноль подряд)
Prompt-заметки → ноль разделении (2 реплики). Весовое вмешательство f45995e3 → both_failed и нулевой эффект. Оба класса исчерпаны на этом критерии ⇒ переход к переносу на другие задачи с внешним grader, где качество и экономия меряются отдельно, при бюджете, который не обрывает прогоны.
""",encoding='utf-8')
print('ok')
