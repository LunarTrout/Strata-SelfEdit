import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 250:批量 скрининг proposals — шум доминирует, gold-предпочтение неустойчиво
- 4 proposals × 3 fail-case × 3 повтора (tools/_screen_proposals.py): ни один не даёт
  устойчивого сдвига к gold. ridge-l23-attn_output на pair17-fail: delta_yes
  −0.23/+1.39/+1.22, delta_no −0.19/+1.19/+0.09 ⇒ yes и no двигаются ВМЕСТЕ (generic
  scale shift), один прогон выбивается. l19-compile-rank4 на word_sorting: «2» +0.63/−0.73/+0.34 —
  знак плавает между прогонами.
- Подтверждение урока 249: порог ≳0.6 и ≥3 совпадающих прогонов ни один кандидат не
  проходит; counted-триалы на эти proposals не тратились (экономия ~80–150 c каждый).
- Вывод: скрининг как генератор гипотез работает, как гейт — нет; нужен эффект, который
  двигает gold-токен ПРОТИВ альтернативы стабильно, а не общий сдвиг шкалы.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 250')