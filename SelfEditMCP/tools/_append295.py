import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 295: dyck при chunk 4096 и N=8 — дифференциал по-прежнему не отделим
- Адаптер **f31183d0** × scale5 flip на dyck-gap (4925 токенов, gold '11'/'no'),
  chunk **4096**, N=8, diff = margin_cand − margin_base (tools/_screen_dyck_diff_chunk4k.py,
  артефакт trials/evolution/dyck-diff-chunk4k.json):
  - real: mean_diff **+0.0996**, sd_diff **0.384**, margin_base 0.676–1.546
  - random: mean_diff +0.018, sd_diff **0.179**, margin_base 0.875–1.294
  ⇒ разница средних (~0.08) пренебрежимо мала против sd (0.18–0.38); gold-дифференции нет.
- Итог: даже при сниженном шумовом поле (урок 294) и N=8 класс direction-правок не
  выполняет критерий урока 250 на passing-кейсе; counted-триалы не отправлены.
- Правило подтверждено на четырёх точках: dyck passing, rare frontier, multistep gap,
  дифференциальная метрика (уроки 287–295).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 295')