import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 268: первый counted LOSS — grounded CAA регрессирует на passing-кейсе
- Триал **58752d380896d4fda6203560** (адаптер **fea9b15d**, L23 CAA diff_norm 0.849 из
  correct '}]}' vs wrong ')}{]' на dyck-формулировке), манифест v2 с бюджетом 16000:
  - multistep_arithmetic-0: **both_failed**
  - dyck_languages-0 (held_out): base **pass**, candidate **fail** ⇒ вердикт **loss**,
    `stop_reason: Diagnostic stopped at loss`, losses 1, wins 0, pairs 2, 110.0 с,
    tokens_spent 20197/16000.
- Значение: скрин-эффект до 1.87 (> random 0.56, порог 0.7) **не только не флипнул
  вердикт, но и регрессировал** на кейсе, который base решает ⇒ direction из средних
  активаций повреждает succeeding-p поведение; harm-гейт теперь имеет counted-доказательство.
- Это первый в инвентаре случай, когда held_out-нога оценена и дала loss (ранее триалы
  обрывались на бюджете или давали both_failed) ⇒ протокол с бюджетом ≥ sum×1.3 работает.
- Веса редактора не менялись; improvement не заявлен; адаптер помечен как вредный.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 268')