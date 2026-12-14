import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 264: найден passing-контроль — контраст win/loss стал доступен
- Триал **b5ba8a79** (controls-probe-2, baseline): **dyck_languages-0 PASS** (493 ток.,
  7.2 с), linguini-0 fail (616 ток.), object_counting-0 fail (обрыв на 512);
  boolean_expressions-0/spatial_reasoning-0 ещё выполнялись на момент чтения.
- Значение: впервые в инвентаре есть base-passing кейс ⇒ можно собрать пару
  (genuine-gap multistep_arithmetic-0 при wall 8192, триал 21d17c46) × (passing dyck-0)
  для harm-контроля и контраста direction; ранние провалы объяснялись отсутствием
  passing-ноги, а не только шумом.
- Грабля подтверждена: budget манифеста должен покрывать sum(max_tokens) (прошлый
  прогон 1a105ed1 остановлен на 7529/6000).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 264')