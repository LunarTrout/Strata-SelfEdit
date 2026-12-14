import io

NL = chr(10)
add = (NL + NL + '## Урок 64. Правка не снижает неполноту списка' + NL +
       'word_sorting-1 (off, 9.4 s): blk.13.ssm_out 0.05 (d441feed8c22d751629b788b) даёт missing=2 extra=0 — ровно как base-линия; ' +
       'прогноз «без улучшения» подтверждён на измеренном пер-кейс критерии list-completeness.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')