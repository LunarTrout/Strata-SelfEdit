import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 292: дифференциал margin (gold vs альтернатива) не стабилен — noise доминирует
- Целевой критерий урока 250 (двигать gold ПРОТИВ альтернативы) проверен напрямую:
  адаптер **f31183d0** × scale 5 flip на dyck-gap, real vs random × 3, метрика
  diff = margin_cand − margin_base (tools/_screen_diff_margin.py, артефакт
  trials/evolution/diff-margin-screen.json):
  - real diff: …/−0.032 (KL ≤0.019)
  - random diff: +0.007 / −0.230 / −0.020
  - при этом сам margin_base плавает 0.79–1.17 между идентичными прогонами
  ⇒ дифференциал уtopляет в шум; gold-дифференции нет; counted-триал не отправлен.
- Вывод: даже при отделимой величине absolute-сдвига (урок 290) относительный сдвиг
  gold-vs-alternative неустойчив ⇒ класс direction-правок не выполняет критерий переноса
  на трёх точках (dyck passing, rare frontier, multistep gap) и на прямой метрике.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 292')