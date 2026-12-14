import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 287: compose с max_frobenius=2 — magnitude-баланс не создаёт сигнала
- Compose (op=compose, max_frobenius 2) из fit-l23-decode + effect-direction → proposal
  698f8309 (Frobenius **0.159**, rank 2) → адаптер **7adb370f6aba01e23ebda9da**.
- Скрин на реальных 4925 токенах dyck-gap с gold '11'/'no', real vs random той же
  суммарной нормы × 3 (tools/_screen_compose.py, артефакт
  trials/evolution/compose-frob2-screen.json): real «11» 0.036 «no» −0.060 (KL ≤0.007);
  random «11» 0.470/0.386/0.380 ⇒ **random больше real**, отделимости нет; counted-триал
  не отправлен.
- Грабля: build_projection_program требует поле `op` (fit/compose), не `kind`.
- Вывод: magnitude-баланс через Frobenius-cap не превращает суб-различимые направления
  в вердикт-сигнал (подтверждение уроков 259/282–286).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 287')