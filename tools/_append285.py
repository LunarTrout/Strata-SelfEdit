import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 285: fit-механизм точен (err 0.095), но эффект не отделим от random
- Fit на живых L23 decode-снапшотах (пара 5aecefa6 vs 1b9ab597, protection 0.1, ridge 0.01,
  rank 1) → **fit_relative_error 0.0954** (значительно ниже исторических 0.76–0.81),
  protected_shift_rms 0.835, proposal c6d203b3 → адаптер **0c58bfdaf6c66a4ea10ba411**
  (trials/evolution/fit-l23-decode.proposal.json, lefts 2048 / rights 4096).
- Скрин на реальных 4925 токенах dyck-gap с gold '11'/'no', real vs random × 3
  (tools/_screen_fit_l23.py, артефакт trials/evolution/fit-l23-screen.json): real «11»
  0.021 «no» −0.173 (KL ≤0.014); random «11» −1.716/−1.252/−0.007 ⇒ **random больше real**,
  отделимости нет; counted-триал не отправлен.
- Вывод: низкая reconstruction error НЕ означает поведенческий сигнал — fit описывает
  разницу состояний, а не вердикт-направление (подтверждение правила уроков 259/282–284).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 285')