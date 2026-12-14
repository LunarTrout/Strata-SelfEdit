import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 277: driver pi_workspace даёт чекпоинты; fork требует oracle в каждой ветке
- Гипотеза подтверждена: триал **7c135e22** (driver `pi_workspace`, capture_checkpoints=true)
  вернул `checkpoints: [0,1,2,3,4]` — в contrast с пустым массивом у **a33e9954**
  (driver `workspace`) ⇒ источник скрытых состояний на общем префиксе доступен.
- Fork-гейты по порядку: `leg must be base or candidate` → для baseline-триала нужен
  `leg=base`; затем `Unknown completed leg` при leg=candidate; затем
  `Missing oracle.tests_code or container oracle.command` → **каждая branch должна нести
  свой oracle** (graders + tests_code из манифеста). После этой правки fork поставлен в
  очередь: триал **e754b4e11056f826385e891c** (ветки obs/int/ctl, адаптер 5a6aff41,
  checkpoint 0, max_steps 3, max_tokens 9000, wait_seconds 0).
- Артефакт базовой ноги (103635 B) содержит только events/files/trajectory — скрытых
  состояний в нём нет; их даёт именно fork с чекпоинтов.
- Веса редактора не менялись; improvement не заявлен; вердикт forks будет прочитан
  следующим ходом через trial_result.
"""
with io.open(p, 'a', encoding="utf-8") as f:
    f.write(entry)
print('appended 277')