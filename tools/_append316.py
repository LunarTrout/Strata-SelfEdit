import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 316: multi-position GDN-контраст отклонён позиционным гейтом — ветка закрыта
- Попытка усреднения по позициям (capture_decode L22 position 100 и 300 на 200-токенном
  префиксе) отклонена: decode-capture требует позицию **≥ длины промпта** (генерированные
  токены), 100/300 внутри промпта → ошибка «Decode capture target was not executed»;
  multi-position контраст не_constructable без длиннее префикса.
- Итог GDN-ветки закрыта как signal-poor: capture работает без рестарта (312), contrast
  суб-порогов 0.212 (313), fit не конструктable (314), адаптер 5a62aad1 не отделим на
  boolean (315), multi-position отклонён позиционным гейтом (этот урок).
- Класс direction-правок закрыт на **четырнадцати точках** (13 QSA + GDN); открытый путь —
  смена класса mechanism'а вне projection-steering либо ресурс на capture-enabled прогон
  с hidden states и вердикт-контрастом (уроки 287–316, docs E2/E3).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 316')