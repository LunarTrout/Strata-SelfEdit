import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 279: чекпоинты pi_workspace не содержат token-ids → hidden states недостижимы из них
- Артефакт ноги **7c135e22/tb-rare-mineral.base.json** (103635 B): keys trajectory(blobs/…)/
  steps(4)/files(p.npy,q.npy,…)/params; поиск по подстрокам: `input_ids` — **False**,
  `logits` — **False**, совпадения «token»/«prompt_tokens» относятся только к max_tokens
  и usage ⇒ токенов шагов нет, значит скрытые состояния чекпоинтов нельзя привязать
  к позициям и использовать как source/donor для direction.
- Итог: путь «hidden states на общем префиксе» закрыт тройным blocker'ом — parent-гейт
  fork (урок 255), infra-abort восстановления сессии (урок 278) и отсутствие token-ids
  в артефактах (этот урок). Единственный работающий источник — resident-движковые
  captures, но их эффекты суб-порожны (уроки 271/274).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 279')