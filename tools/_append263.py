import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 263: multistep — genuine gap при wall 8192; контрольные кейсы тоже fail на base
- Триал **21d17c46** (baseline, wall-probe): multistep_arithmetic-0 при max_tokens **8192**
  сгенерировал 6875 completion токенов и всё равно **fail** ⇒ провал НЕ бюджет-артефакт,
  а genuine capability gap (снимает прежнюю гипотезу урока 262 о truncation).
- Триал **1a105ed1** (controls-probe): boardgame_qa-0 fail (836 ток., 9.8 с),
  temporal_sequence-0 fail (обрыв на 1024, 12.0 с); dyck_languages-0 не выполнен —
  `stop_reason: token budget exhausted: 7529/6000` ⇒ грабля: budget манифеста должен
  покрывать sum(max_tokens) всех кейсов, иначе parcial-прогон.
- Вывод: на выбранных кейсах base систематически неправ, passing-контроль не найден ⇒
  контраст win/loss для direction по-прежнему недоступен; путь через эти кейсы закрыт.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 263')