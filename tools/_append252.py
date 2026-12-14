import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 252: CAA end-to-end за секунды подтверждён снова; грабли позиционного гейта
- probe_activations(2 grounded prompts, L23) → make_direction(alpha=1) → адаптер
  **87735e7d128ff9d495cb720f**, difference_norm 0.849 — на границе порога различимости
  0.7 (урок 251) ⇒ дешёвый скрининг не пропускает; counted-триал не отправлен.
- Грабля: projection_diagnostic position обязан быть < len(tokens)−1; отправка 54
  токенов с position 849 → «projection position must be within prefill» (run b5198629).
  Повтор с полными 851 токенами pair17-fail (run 399d5b2f) — diagnostic не завершился
  (log пуст), не ждём; fast-loop остаётся штатным скринером.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 252')