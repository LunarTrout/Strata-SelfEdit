import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 312: GDN-слоты live без рестарта, но L22-контраст суб-порогов
- `list_editable_tensors` подтвердил **factored_targets** с ssm_out на всех слоях (0–39);
  `capture_decode` на **L22** прошёл без рестарта (раны 6bf25b96 с 5a6aff41, c93caae2
  с f31183d0) ⇒ новый класс механики (GDN edits) технически доступен в текущем protocol.
- `contrast_proposal(source=6bf25b96/before, donor=c93caae2/before)` → proposal cd7d3b86:
  gain 0.603, relative_output_shift **0.212** (< порога различимости 0.7) ⇒ суб-пороговый,
  как L23 decode-contrast 0.263 (урок 274); pack/скрин не выполнялись (экономия префиллов).
- Вывод: GDN-ветка opens technically, но первый замер показывает тот же дефицит сигнала,
  что и QSA; класс direction-правок остаётся закрытым (13 точек, counted-урок 311).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 312')