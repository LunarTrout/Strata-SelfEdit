import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 302: object_counting/boolean — genuine gaps при wall 2048 (не truncation)
- Триал **ea9fb12d420d339f2c1c0a92** (baseline, wall 2048, бюджет 6000):
  - object_counting-0: fail, **641** completion токенов (wall не достигнут) ⇒ genuine gap
  - boolean_expressions-0: fail, **1405** токенов (wall не достигнут) ⇒ genuine gap
  - partial из-за `stop_reason: token budget exhausted 7651/6000`, но обе ноги оценены.
- Значение: два кейса с систематическим провалом base и достаточным budget — кандидаты
  для contrast-пар (genuine-gap цель + passing control dyck_languages-0, урок 264/273).
  Direction'ы ранее их не флипали (урок 288 на multistep), но это первая пара с
  измеренными spend под wall ⇒ бюджет-артефакт исключён.
- Грабля подтверждена в 4-й раз: бюджет манифеста должен покрывать sum(max_tokens)×1.3
  (7651 > 6000 → partial).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 302')