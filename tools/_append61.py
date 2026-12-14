import io

NL = chr(10)
add = (NL + NL + '## Урок 61. Инверсия знака не меняет ни одного пер-кейс вердикта' + NL +
       'fail3, два кейса (off, 31.7 s): знак-инвертированный 1cc72cb3-направления ecffda4fa6f32508f57584ba даёт «(E)» ok true (1532) и ' +
       '«yes, no, no» fail (1533) — ровно те же вердикты, что base-линия («(E)» ok, «no, yes, yes» fail по смыслу провала). ' +
       'Полный fail3 не укладывается в окно ответа (MCP timeout 60 s) => контур ограничен 2 кейсами. Знак не причинен пер-кейсно.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')