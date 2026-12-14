import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 248: 182 — навязанный выбор операции ломает формат, а не исправляет инверсию
- logic_opchoice на ledger-182 (префикс 42 токена, limit 393): empty → status inconsistent,
  final «no, yes, no»; opname → format (цепочка перестроена в «invert(...)»-стиль);
  neutral → format; opparen (TRUE/FALSE + скобочная операция) → format.
- Манипуляция «выбор операции» на 182 меняет ПОВЕДЕНИЕ (структура цепочки), но вердикт
  остаётся неверным/непарсящимся: разделением выбора и исполнения провал не лечится.
- Инсуфляция подсказки = смена критерия, не улучшение: не использовать как путь.
- Вывод для системы: 182 остаётся diagnostic-only (внешний разбор зависимостей, урок 201);
  перенос в веса требует grounded win/loss пар с яркой линейной сигнатурой, а не cue'ов.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended')