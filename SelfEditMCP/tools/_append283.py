import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 283: rank-2 композиция grounded-направлений не отделима от random
- Композиция effect-direction (base vs patch, L23) + финализационный контраст f31183d0
  → proposal trials/evolution/rank2-composed.proposal.json (rank 2, lefts 2×2048,
  rights 2×4096). Скрин на реальных 4925 токенах dyck-gap с gold '11'/'no',
  real vs random той же суммарной нормы × 3 (tools/_screen_rank2.py, артефакт
  trials/evolution/rank2-composed-screen.json): real «11» 0.245 «no» 0.472 (KL 0.053);
  random «11» 0.299/−0.571/0.115, «no» 0.381/−0.354/0.271 ⇒ перекрываются, отделимости нет;
  counted-триал не отправлен.
- Подтверждение правила урока 282: композиция рангов не создаёт вердикт-сигнала там,
  где одиночные направления суб-различимы (уроки 259/266/271/274/280–282).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 283')