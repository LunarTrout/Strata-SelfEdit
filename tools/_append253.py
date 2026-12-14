import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 253: grounded CAA yes/no → counted-триал 3/3 both_failed (67.5 с)
- Адаптер **87735e7d128ff9d495cb720f** (CAA из «yes,yes,yes» vs «no,no,no» на L23,
  difference_norm 0.849): триал **1479c10d0bdf20ce1e3685e7** на stable-fail-three —
  sarc/nycc/multistep все **both_failed**, wins 0, tokens_spent 7951.
- Подтверждает уроки 242–244: grounded CAA даёт измеримый сдвиг без переноса на
  вердикты; diff_norm 0.849 (чуть выше шума 0.68) не достаточен для флипа.
- Грабли submit_trial (записаны для будущего): inline-бандл требует held_out case +
  experiment.source_family + local_trial, совпадающий по parent/candidate/runtime/grading;
  manifest_ref stable-fail-three проходит гейт без experiment — штатный путь кандидата.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 253')