from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 114: исправление части 113 — это извлекаемость, не юникод (2026-12-13)

Проверено по коду грейдеров: `trials_runner.normalize` только casefold + срез пробелов/знаков; `à` сохраняется, поэтому `'talàm' == 'talàm'` совпало бы. Причина fail в `5629bc91562a78a928f5c75b` — **`exact_answer` сравнивает весь вывод** с target, а не последнюю строку: `\boxed{talàm}` внутри 6542 токенов.reasoning даёт fail при视觉上 correct ответе.

Значит правило不变 и сильнее: для BBEH-подобных пакетов нужен **объявленный** `final_line` или boxed-regex грейдер alongside strict; юникод-нормализация не является проблемой (проверено), а вот сравнение полного вывода — да. Доска `bench-score.py` должна считаться по объявленному извлекающему грейдеру, иначе linguini/word_sorting систематически занижены.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))