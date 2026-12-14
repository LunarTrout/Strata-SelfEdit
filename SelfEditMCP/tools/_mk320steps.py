import pathlib
pathlib.Path('trials/logic-fork/traj320_steps_fix.md').write_text("""# TRAJ-320 — второй артефакт критерия: max_steps=2 запрещает сдачу

`10706d2698203148c7da09b0` (та же композиция `260c5dc4`, wall 5000 / max_steps 2): clean, pairs=3, 3/3 both_failed.
Разбор ног (`traj320_legs_10706d26.json`):
- truncation-артефакт устранён: 4 из 6 ног дописали файл целиком (obs base 4629 tok, obs cand 3650, ctl base 3655 finish=None);
- оставшиеся 2 упёрлись в wall на шаге 2;
- **ни одна нога не имела шага на сдачу**: при max_steps=2 цикл «write harness -> run -> final» структурно невозможен, поэтому both_failed здесь следствия дизайна, а не правки.

Дополнительное измерение: `tokens_spent=45849` при `token_budget=40000`, но `partial=false` — гейт считается по сумме заявленных max_tokens, а не по фактическому расходу; значит прежние обрывы (43252/47043/52273) происходили не от этого поля.

Минимальная правка: wall 4000 / **max_steps 3** (нужен шаг сдачи), тот же префикс и адаптер -> изолирует только фактор числа шагов.
""",encoding='utf-8')
print('ok')
