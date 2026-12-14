import io

NL = chr(10)
body = ('screen-verdict.py на r1/r2 одного адаптера: candidate {ta-1: runs 1 exact 1; wol-0: runs 1 exact 1}, base {} -> REJECT_insufficient_runs. '
        'Base кэшируется по case_key, поэтому повторы одного кейса не дают независимых base-ног; отсев обязан использовать разные кейсы.')
add = NL + NL + '## Урок 109. Повторы одного кейса не создают независимых base-ног' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')