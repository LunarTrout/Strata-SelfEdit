import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 267: grounded CAA на passing-кейсе → counted-триал partial, wins 0, harm-нога не оценена
- Триал **5cc360ede1c8aa5e2b7472ce** (адаптер **fea9b15d**, L23 CAA diff_norm 0.849 из
  correct '}]}' vs wrong ')}{]' на dyck-формулировке): multistep_arithmetic-0
  **both_failed**; dyck_languages-0 (held_out) база запущена, но вердикт не выставлен —
  `stop_reason: token budget exhausted: 12684/10000`, status partial, wins 0, 84.8 с.
- Вывод: измеренный скрин-эффект (до 1.87 > random 0.56, урок 266) **не дал флипа
  вердикта**; harm-контроль (passing dyck) не засчитан из-за бюджет-артефакта ⇒ результат
  неинтерпретируем как провал механизма, но и не подтверждение переноса.
- Грабля (третья): budget манифеста должен покрывать sum(max_tokens) С запасом; иначе
  held_out-нога остаётся неоценённой и триал partial (прогоны 1a105ed1, b5ba8a79, 5cc360ed).
- Класс direction-правок: 23+ counted-триала / 0 wins; grounded пары на passing-кейсе
  дают сдвиг выше шума, но не вердикт-флипы.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 267')