import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 257: GDN-слоты скринированы — тот же шум, класс слотов исчерпан в обе стороны
- ridge-l13-ssm_out (GDN L13) и l19-gentle (QSA L19) на pair17-fail + word_sorting-0,
  3 повтора: deltas плавает по знаку (yes +0.47/−0.73/+0.30; «2» +0.11/−0.07/−0.66),
  margin_b сам плывёт 0.12–1.59 ⇒ внутри полосы шума ≥0.7 (урок 251).
- Подтверждение: ни QSA-, ни GDN-слот не даёт устойчивого differential к gold;
  counted-триалы не тратились. Класс direction-правок исчерпан во всех типах слотов.
- 5 триалов этого хода проверены по обеим ногам: 4 invalid на preflight-гейтах
  (duplicate holdout, source_family, local_trial, parent mismatch), 1479c10d = 3/3
  both_failed (wins 0).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 257')