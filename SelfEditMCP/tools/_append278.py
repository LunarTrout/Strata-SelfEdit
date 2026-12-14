import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 278: fork из чекпоинта упал на инфраструктурном abort (не механизм)
- Триал **e754b4e11056f826385e891c** (fork с checkpoint 0 триала 7c135e22, ветки
  obs/int/ctl, адаптер 5a6aff41): вердикт **error** — «Pi did not reach a completed
  response: aborted», tokens_spent **0**, ungraded 1, stop_reason «Diagnostic stopped at
  error»; runner.log пуст (0 B), но артефакты ног созданы (obs.base.json 101739 B,
  obs.candidate.json 101982 B) с `content: None` ⇒ прерывание pi-сессии, не провал адаптера.
- Изоляция: state.json `error: None`, stage done, status failed; pairs.partial показывает
  base.error = тот же abort ⇒ causa в driver/session-восстановлении, а не в intervention.
- Следствие: путь «hidden states через fork» сноваblocked (после parent-гейта урока 255);
  рабочий источник скрытых состояний — resident-движковые captures (capture_decode/projection),
  но их эффекты суб-порожны (уроки 271, 274).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 278')