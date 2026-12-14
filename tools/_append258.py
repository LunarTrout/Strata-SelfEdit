import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 258: пакетный скрин пула proposals слишком дорог — точечные пробы остаются
- _screen_named_pool.py (~20 именованных proposals × 2 кейса × 3 повтора) не завершился
  за 900 с ⇒ ~7–8 с на prefill-прогон в этом harness (не 1 s, как fast-loop на коротких
  токенах); полный пул скринить нерационально. named-pool-screen.json не записан.
- Движок жив (health ok), counted-триалы не тратились; класс direction-правок закрыт
  по урокам 250/257 (шум ≥0.7, ни QSA-, ни GDN-слот не даёт устойчивого differential).
- Практическое правило: скрининг использовать точечно (1 proposal × 1 кейс × 3 повтора,
  ~25 с) как генератор гипотез, не как перебор пула.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 258')