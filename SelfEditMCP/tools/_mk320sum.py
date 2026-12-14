import pathlib
rows = """# TRAJ-320 сводная таблица измеренных прогонов (один префикс checkpoint 1, один критерий)

| триал | адаптер / механизм | wall/steps | вердикты | класс ошибки ног (offline-прогон харнесса) |
|---|---|---|---|---|
| 07df8b7f | bare (prompt-заметки) | 6000/4 | obs fail, sham PASS(засчитан fail — артефакт имени файла), int fail | hand-gold; int построил random-харнесс, обрыв |
| a41a2d30 | bare | 8000/5 | 3/3 fail | gold; int — расхождение с собственным референсом |
| 88f390f0 | f45995e3 (L23 effect-direction, gain 16.19/shift 1.11) | 8000/5 | obs both_failed | base PASS(3074 tok), candidate fail — дисперсия > эффекта |
| cea7a6de | 6e1ec710 (GDN L16 ssm_out, shift 0.999) | 6000/4 | obs both_failed | «слияние через промежуток» у обеих ног |
| de79cc99 | 6e1ec710 | 3000/3 | 3/3 both_failed | **артефакт truncation** (reasoning съедал бюджет) |
| 4781d603 | 260c5dc4 (QSA L23 + GDN L16 композиция) | 3000/3 | 3/3 both_failed | **артефакт truncation** (identical reasoning на шаге 1) |
| 10706d26 | 260c5dc4 | 5000/2 | 3/3 both_failed | **артефакт дизайна**: нет шага сдачи |
| 1b538e5f | 68a24456 (QSA L19 + GDN L22 ms) | 4000/3 | 2 pairs both_failed | gold-арифметика (40 vs 32), один SyntaxError |
| 2c0d604a | 2ddf4474 (QSA L19 + GDN L22 contrast) | 4000/3 | 2 pairs both_failed | gold-арифметика ([4,4] vs [8]), SyntaxError |

## Что из этого следует (измеренное)
1. Критерий достижим только при wall>=4000 и max_steps>=3; три прогона до этого были артефактами бюджета/шагов и не являются нулём эффекта.
2. При валидном бюджете пять разных адаптеров (одно тензорное направление, один GDN, три композиции) дают одинаковый класс отказа — арифметика hand-gold в первом же харнессе; вердикт не флипает ни у одной пары.
3. Разница reasoning между ногами 2044–3092 без систематического знака => правка меняет объём рассуждения, не выбор действия.
4. Метрика `tokens_spent` несогласована с суммой completion-токенов ног (19724 против 45567), поэтому бюджетные обрывы нельзя трактовать как провал ног.
"""
pathlib.Path('trials/logic-fork/traj320_summary_table.md').write_text(rows,encoding='utf-8')
print('wrote trials/logic-fork/traj320_summary_table.md')
