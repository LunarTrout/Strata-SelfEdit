import io

NL = chr(10)
add = (NL + NL + '## Урок 58. Harness-кэш фиксирует base-линию, но не даёт повторных base-сэмлов' + NL +
       'bench_measure без адаптера на suite fail3 (off): pass 1 / fail 2 — boolean_expressions-0 «(E)» ok, ' +
       'web_of_lies-1 «no, yes, yes» против «no, yes, no», word_sorting-1 fail; все ноги cached true. ' +
       '=> детерминированная base-линия 1/3 годится как линия сравнения, но повторных независимых base-наблюдений контур не даёт.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')