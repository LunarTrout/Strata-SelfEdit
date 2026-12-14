import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 317: супрапороговый GDN-сдвиг 1.141 не даёт значимой отделимости на multistep
- Контраст из валидных generated-позиций L22 (ran a4f49ed4 pos 644 с 5a6aff41, 3137bd06
  pos 647 с f31183d0, multistep-префикс 643 токенов) → proposal 0221314a: gain 0.236,
  relative_output_shift **1.141 > порога 0.7** — первый супрапороговый GDN-сдвиг; упакован
  в адаптер **10b072c7d8b753b414e9100f** (tensor blk.22.ssm_out.weight).
- Скрин delta-diff на multistep префиксе (gold «35» vs alt «not»), scale 5, chunk 4096,
  N=**8**, против random той же нормы (tools/_screen_gdn_ms2.py, артефакт
  trials/evolution/gdn-multistep-screen.json): real mean_dd **−0.331** (sd 1.015) против
  random **−1.283** (sd 1.255) ⇒ разница средних ~0.95 при sd 1.0–1.3 ≈ 0.8 sd — маргинально,
  не значимо; counted-триал не отправлен (критерий урока 250: стабильный знак + различимость).
- Итог GDN-ветки закрыта: технически открыта (capture без рестарта, factored_targets), но
  ни суб-пороговые контрасты (0.212, 313), ни супрапороговый (1.141, 317) не дают отделимости;
  класс direction-правок закрыт на **пятнадцати точках** (13 QSA + 2 GDN).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 317')