import io

NL = chr(10)
body = ('6bc3123c против base на word_sorting-1+time_arithmetic-0 (off/temp 0): кандидат ws-1 fail (пропуск companion/muslim, 1441), ta-0 ok («[Emma, Lily]», 2109); base (кэш) оба fail. '
        'screen-verdict: exact-match gain 0/0, REJECT_insufficient_runs => вердикт-level «улучшение» не подтверждается критерием точного совпадения.')
add = NL + NL + '## Урок 110. Вердикт-level выигрыш не равен exact-match выигрышу' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')