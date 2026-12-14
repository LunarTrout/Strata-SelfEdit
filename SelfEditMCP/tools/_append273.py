import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 273: первый clean non-partial триал — tie без регрессии, но +121 токенов costs
- Триал **448780c99613bcc9dc273478** (адаптер **5a6aff41**, multi-pair L23, diff_norm 0.398),
  манифест verdict-contrast-dyck-linguini (dyck held_out wall 1024 ≥2×observed spend 493):
  - linguini-0: **both_failed**
  - dyck_languages-0: **tie** (base pass, candidate pass)
  - wins 0, losses 0, ties 1, `tokens_saved_on_joint_pass −121` (кандидат потратил на 121
    токенов больше base на joint-pass), partial **false**, 41.5 с, tokens_spent 13043/20000.
- Значение: первый прогон с оценённой harm-ногой без обрыва по бюджету ⇒ адаптер
  **безопасен** (нет регрессии на passing-кейсе) но **неэффективен** (tie + рост расхода).
  Это отделимо от уроков 268–269, где loss был частично truncation-артефактом: здесь wall
 Podнят до 1024 и вердикт чистый.
- Протокол работает: budget ≥ sum(max_tokens)×1.3 + wall ≥2×observed spend давали
  интерпретируемый вердикт (ср. partial-прогоны 1a105ed1/b5ba8a79/5cc360ed).
- Класс direction-правок: 24+ counted-триала / 0 wins; multi-pair адаптер — безопасный,
  но без эффекта; harm-гейт закрыл dose-путь на fea9b15d; effect-direction отклонён скрином.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 273')