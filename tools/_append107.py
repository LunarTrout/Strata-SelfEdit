import io

NL = chr(10)
body = ('6bc3123c4e0fd845ffb76a39 (Frobenius 0.02, proposal 2fb7b8eb) на word_sorting-0+time_arithmetic-0: прогон 1 — 1 pass / 1 fail '
        '(time_arithmetic ok, 1428 токенов), прогон 2 — 0 pass / 2 fail («[Jason, Lily, Emma]», 1968; «Thought 3», 88). '
        'Вердикт flip при том же адаптере/входе/temp 0 => правило >=2 совпадающих партий отвергло кандидата до counted-триала.')
add = NL + NL + '## Урок 104. Правило двух повторов отвергло Frobenius-0.02 инстанс' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')