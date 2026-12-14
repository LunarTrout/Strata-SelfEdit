import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 251: null-контроль — сам prefill не детерминирован, шум движковый
- pair17-fail, 4 идентичных base-прогона БЕЗ адаптера (fast-loop): base_yes spread
  **0.2977**, base_no spread **0.6846**, margin_b 0.84–1.44, KL до 0.025.
- ⇒ Разброс скрининга урока 249 — НЕ артефакт адаптера, а недетерминизм chunked
  prefill/KV движка. Порог различимости для любого screen-эффекта ≥ ~0.7 логита.
- Практическое правило: fast-loop годится только для эффектов >0.7 (например
  intervention-deltas 5–11 из уроков 236/243), всё остальное — генератор гипотез.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 251')