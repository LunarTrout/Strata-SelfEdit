import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 301: dyck base уже сильно за gold (~2 логита) → кейс непригоден как contrast
- Identity-плечо (zero-left) на dyck-gap, chunk 4096, 3 повтора
  (tools/_screen_base_headroom.py, артефакт trials/evolution/dyck-base-headroom.json):
  - «11» (gold): 15.98 / 14.42 / 15.56
  - «no» (альтернатива): 13.98 / 13.11 / 13.55
  ⇒ base предпочитает gold на **~2 логита стабильно** (margin letters 0.56–1.06 отражает
  другую пару); это не tie-artifact в target-пространстве, но и не headroom для флипа —
  intervention'ы двигают оба таргета вместе (уроки 290–291), t.e. dyck годится только как
  harm-контроль (base pass), а не как цель для direction.
- Согласуется с уроком 247 (base уже прав там, где вердикт fail) и объясняет 0 wins на
  dyck-паре: контраст requires case where base systematically WRONG (multistep gap —
  genuine, но direction'ы его не флипают, урок 288).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 301')