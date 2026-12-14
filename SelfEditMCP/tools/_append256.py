import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 256: фрг-путь закрыт окончательно — parent-гейт несовместим с инвентарём
- Триал 54d10c9b: adapter b10d72c6, target_parent null, baseline_id null; fork с любым
  адаптером (87735e7d и самим b10d72c6) → «parent_id differs from the candidate
  artifact's declared parent». Контраст bare-vs-adapter на общем префиксе через
  fork_workspace_trial недостижим: фрг требует триала, где candidate-нога имеет
  собственный parent-адаптер И отличается вердиктом от base — в инвентаре нет.
- Итог: все источники grounded-скрытых состояний для direction закрыты protocol'ом;
  класс projection-steering исчерпан (22 counted-триала / 0 wins, шум ≥0.7 измерен).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 256')