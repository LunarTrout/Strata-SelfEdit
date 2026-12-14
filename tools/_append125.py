import io

NL = chr(10)
body = ('relaxed-extraction.py по 371 сохранённым job-строкам: в loss-кейсе word_sorting-0 base tail «2» против candidate tail «3» при gold «2» '
        '=> потеря реальная, не артефакт извлечения; both_failed-строки обрываются внутри рассуждения (ответ не произведён).')
add = NL + NL + '## Урок 119. Relaxed-extraction отделил реальный вред от ложных non-pass' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')