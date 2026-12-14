import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 249: измерен шум fast-screen — одно-прогонные дельты невалидны
- pair17-success (513 токенов) + l19-gentle, 3 идентичных прогона: delta_yes
  0.123/0.084/0.284; delta_no 0.013/−0.246/−0.917; base margin A/B 1.03/1.09/0.40.
- Т.е. даже при identical prefill+адаптер дельты разбросаны на ~±0.6 логита и base
  margin плавает 0.4–1.1 ⇒ скрининг требует ≥3 повторов и порог ≳0.6, иначе шум.
- Это калибрует предиктор: эффекты <0.6 не различимы; ранние «+» сигналы fast-loop
  были внутри полосы. Fast-loop остаётся валидным как дешёвый генератор гипотез,
  не как гейт вердикта.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 249')