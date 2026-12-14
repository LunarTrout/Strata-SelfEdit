import io

NL = chr(10)
blocks = [
    ("Урок 133. Предсказатель совпал с реализованным эффектом в ~1%",
     "run `b6e988e5…`: ||sham.L23.after − sham.L23.before|| = **5.088140**; `predict-edit-shift.py` на том же снимке предсказал **5.037763** "
     "(ошибка ~0.99%). Величина правки предсказывается до прогонов; остаются знак и полезность."),
    ("Урок 134. Кросс-задачный rank-1 fit отвергнут метрикой, а не прогоном",
     "`fit_projection_adapter(word_sorting → boolean, rank 1, ridge 0.05, protected sham)` → proposal `16e66d67…`: fit_relative_error **0.8198826** "
     "и protected_shift_rms **0.9340377** против within-case **0.0099010**/null ( ухудшение ~83×). Новый гейт **`tools/fit-gate.py`** "
     "(пороги 0.05 / 0.0 / ratio ≥ 1) вернул REJECT для кросс-кейсового и PROMISING_NEEDS_SIGN_AND_CONTROL для sham-fit (predicted 5.037763 = 1.39× шума L23)."),
]
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    for title, body in blocks:
        f.write(NL + NL + '## ' + title + NL + body + NL)

with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write(NL + '- Гейт `tools/fit-gate.py`: fit_relative_error ≤ 0.05, protected_shift_rms = 0, predicted_shift ≥ 1× шума сайта; '
            'проверено на `16e66d67…` (REJECT) и `b7e73f6e…` (PROMISING_NEEDS_SIGN_AND_CONTROL).\n')
print('ok')