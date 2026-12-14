import io

NL = chr(10)
blocks = [
    ("Урок 145. Защита снижает сдвиг защищённых строк, но ломает реконструкцию",
     "sham-fit с двумя protected-строками (ws0 + boolean, rank 1, ridge 0.1) → `0a04f45e…`: protected_shift_rms **0.30105916711253333** против 0.9340377 "
     "unprotected (3.1× меньше), fit_relative_error **0.9167726011568019** против 0.0099 within-case ⇒ компромисс, кандидат REJECT по обеим метрикам гейта. "
     "Грабль: protected принимает только пути на `.before.f32`."),
    ("Урок 146. Diagnostic-проги безрезультатны для отклика правки",
     "Два запуска с donor-плечом (`4c7f3096…`, `ed0dbe44…`) не wrote артефактов (output-каталоги отсутствуют, run_status done false, log_bytes 0) ⇒ "
     "измеренный intervention-отклик недоступен этим путём; калибровка harm-порога остаётся открытой и опирается только на скрининги (losses 2 / 2 / 1)."),
]
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    for title, body in blocks:
        f.write(NL + NL + '## ' + title + NL + body + NL)
print('ok')