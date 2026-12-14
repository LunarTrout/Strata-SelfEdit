from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 8: наша реальная intervention topology против литературной (2026-12-13)

Факт из `list_editable_tensors`: editable = **только output-проекции** — `blk.{3,7,11,15,19,23,27,31,35,39}.attn_output.weight` и `blk.{0..39}.ssm_out.weight`; input_dim 4096 → output_dim 2048; factored_targets = 40 слотов (QSA на тех же 10 слоях, GDN на остальные).

**Следствия:**
1. **Head-level правок нет.** Литературные target'ы (read heads, колоночные слоты `down_proj`, gated modules) требуют доступа к q/k/v/o или mlp-тензорам; у нас только `attn_output`/`ssm_out`. Значит «12 read heads» мы можем менять только агрегированно, как один выходной вектор направления.
2. **Наш интервенция-объект — residual output каждого блока**, то есть по сути residual steering с rank-1/4 ограничением; это согласуется с Højer/Jarvis control vectors и SAE-decoded probe vectors, но **не** с module-writing.
3. **GDN-слои физически исключены для content** (split-prefill), и они составляют 30 из 40 слотов → наши «40 factored slots» на 75% лежат в канале, не несущем значения. Правки там могут менять только форму/стиль/вероятность повторов.
4. **Вывод по бюджету:** содержательные кандидаты — только 10 QSA слоёв; внутри них доза должна быть ≥ половины квантового шага; проверка — margin gate + retention.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))