import io

NL = chr(10)
body = ('find_experiments вернул измеренное ранее: среди 70 bench-кейсов 133 из 173 non-pass ног содержат gold-строку (~77%) => '
        'часть «провалов» — артефакт извлечения; margin годится только как categorical filter (MDE ~279 токенов); '
        'prefill-only fast-loop с mode=logits невалиден на кэшированных префиксах (KL=0). Для loss-вердиктов нужна declared relaxed-extraction нога.')
add = NL + NL + '## Урок 118. Оракул даёт ~77% ложных non-pass: нужен relaxed-extraction контроль' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')