import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 319: GDN L16 не отделим — 16-я точка закрытия
- Контраст из валидных generated-позиций **L16** (ran f87c249b pos 644 с 5a6aff41, f359a81a
  pos 647 с f31183d0, multistep-префикс 643 токенов) → proposal 87f48fb3: gain 0.409,
  relative_output_shift **0.999 > порога 0.7** — второй супрапороговый GDN-сдвиг на другом
  слое; упакован в адаптер **6e1ec7109c68cc3acd0f6f93** (tensor blk.16.ssm_out.weight).
- Скрин delta-diff на multistep префиксе (gold «35» vs alt «not»), scale 5, chunk 4096,
  N=**8**, против random той же нормы (tools/_screen_gdn_l16.py, артефакт
  trials/evolution/gdn-l16-multistep-screen.json): real mean_dd **+0.341** (sd 1.243) против
  random **−0.267** (sd 1.965) ⇒ разница средних ~0.61 при sd 1.2–2.0 ≈ 0.3–0.5 sd — не
  отделимо; counted-триал не отправлен.
- Итог: **шестнадцать независимых точек** (13 QSA + 3 GDN: L22 суб-пороговый 0.212, L22
  супрапороговый 1.141 маргинальный N=8/≈0 N=16, L16 супрапороговый 0.999 не отделим)
  подтверждают закрытие класса direction-правок по критерию урока 250; выбор слоя GDN
  не меняет вердикт.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 319')