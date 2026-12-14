import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 259: контрольные плечи CAA — эффект не специфичен (random равен real)
- Адаптер **87735e7d** (L23 CAA, diff_norm 0.849) против sign-flip и random той же нормы,
  pair17-fail, 3 повтора каждое плечо (tools/_caa_controls.py, артефакт
  trials/evolution/caa-controls.json):
  - real: yes −0.740/−0.358/−0.113, no −1.209/−0.140/+0.308 → means yes −0.404, no −0.347
  - flip: means yes +0.115, no −0.179
  - random: means yes −0.107, no −0.161
  - stable_sign во всех трёх плечах **False**; все средние |Δ| < 0.7 (полоса шума урока 251).
- Вывод: измеренный сдвиг CAA не отличим от случайного направления той же нормы ⇒ это
  generic perturbation, а не mechanism-specific steering. Объясняет 0 wins во всех
  counted-триалах этого класса (239, 242–244, 253) и согласуется с arXiv 2511.18284
  (magnitude ≠ effect).
- Грабля: fast-loop принимает proposal JSON (rank/tensor/lefts/rights), не factored.cfg;
  unit_direction в ранг-1 адаптера — пары [index, value], нужен dense-вектор output_dim.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 259')