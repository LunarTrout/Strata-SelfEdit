import io

NL = chr(10)
body = ('6bc3123c на time_arithmetic-1: 2/2 точное совпадение («unanswerable», 429 и 1151 токенов), но base на том же кейсе тоже ok '
        '(384 токена) => эффекта нет, counted-триал не отправлен; отсев стоил ~23 s вместо 21119 токенов.')
add = NL + NL + '## Урок 107. Exact-match без base-ноги — ложный сигнал' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')