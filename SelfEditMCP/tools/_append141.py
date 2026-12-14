import io

NL = chr(10)
blocks = [
    ("Урок 131. Предсказатель вклада правки до прогонов (`tools/predict-edit-shift.py`)",
     "fit по реальным input-строкам: `fit_projection_adapter(base.L23 -> sham.L23, rank 1, fp16, ridge 0.01)` -> proposal `b7e73f6e…` "
     "(fit_relative_error 0.0099, relative_target_energy 1.0, left 2048 / right 4096). predict-edit-shift на том же снимке: input_l2 23.839792, "
     "right·input -5.037763, predicted_shift_l2 5.037763 при unit alpha; шум L23 3.646370 => ratio 1.38x. Повторный fit (`7c8c33f5…`) дал идентичные "
     "числа => метрика детерминирована, шум измерителя нулевой, разброс исходит из модели. Перенос на другой кейс (boolean_expressions-0, run `d1b7f0d1…`, "
     "позиция 1196): input_l2 15.526975, predicted_shift_l2 2.454076 => ratio 0.67x — часть правок внутри шума ещё до прогонов."),
    ("Урок 132. Позиция захвата и имена снимков",
     "Позиция обязана быть строго меньше последней: для файла в 1199 токенов приняты только позиции <= 1196 (1 и 1198 отклонены с "
     "'Use a zero-based prefill position before the last prompt token'). Снимки ссылаются полным относительным путём, оканчивающимся на `.before.f32`; "
     "input_format fp16/bf16 читает соседний `.input.u16` (4096 значений для L23-attn input)."),
]
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    for title, body in blocks:
        f.write(NL + NL + '## ' + title + NL + body + NL)

with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write(NL + NL + '### Предсказание эффекта до прогонов (рабочий контур)' + NL)
    for line in [
        '- Метрика: `tools/predict-edit-shift.py <proposal> <site.input.u16>` -> predicted_shift_l2 = |right·x| * ||left||; сравнивать с per-site шумом.',
        '- Измеренные значения: word_sorting-0 **5.037763** (ratio 1.38 к шуму L23 3.646370), boolean_expressions-0 **2.454076** (ratio 0.67) на sham-fit `b7e73f6e…`/`7c8c33f5…`.',
        '- Детерминизм подтверждён повторным fit (идентичные числа) => разброс принадлежит модели, а не измерителю; отсев по ratio < 1 экономит counted-прогон.',
    ]:
        f.write(NL + line)
print('ok')