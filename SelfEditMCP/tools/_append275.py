import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 275: rare-mineral base РЕШИЛ задачу, но провалил вердикт из-за финализационного артефакта
- Триал **a33e9954** (baseline, wall 6000, 8 steps, capture на L23): verdict **fail**,
  371.5 с, 10096 токенов. Трейjectory (`trajectory_checkpoints`) показывает: шаг 4 —
  SLSQP сошёлся, **Objective 1560.07, Sum 500.00000000000085, min 0.0166, max 1.3533**;
  шаг 6 verify подтвердил «All in [0,10]: True»; шаг 7 (solve2.py, 5 seed'ов, maxiter 50000)
  → `error: command timed out after 240 s`; оракл читает **solution.txt**, который не
  записан (модель сохранила x_opt.npy/x_best.npy).
- Значение: провал на frontier-кейсе — **форматово-финализационный артефакт**, а не
  capability gap; вычисление уже доступно модели. Это объясняет часть «both_failed»
  на workspace-кейсах и согласуется с уроком 246 (base давал правильные ответы там,
  где вердикт fail).
- Практическое следствие: для таких кейсов direction должен целиться в финализацию
  (запись solution.txt до таймаута), а не в «решение задачи»; measured-эффект такого
  сдвига в инвентаре отсутствует (урок 274: decode-contrast shift 0.263 < 0.7).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 275')