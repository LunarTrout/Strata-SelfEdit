import io

NL = chr(10)
add = (NL + NL + '## Урок 99. Единственный воспроизводимый быстрый сигнал против измеренной base-ноги' + NL +
       'base на word_sorting-0+time_arithmetic-0 (off/temp 0): оба fail («3», «[Lily, Emma]»); l13 8c8d7e9c: time_arithmetic ok в 2 повторах (1655/1258), word_sorting fail 2/2 => 1 pass / 1 fail. ' +
       'Но в counted-харнессе 3aaca692 base на time_arithmetic-0 прошёл (tie) => сигнал не подтверждён между контурами; improvement не заявляется.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')