import io

NL = chr(10)
add = (NL + NL + '## Урок 53. Метрика не воспроизводится между партиями' + NL +
       'Тот же адаптер 1cc72cb305afe05a74059de9 (Frobenius 0.005, слой 23) на word_sorting-0 (effort off): ' +
       'внутри партии — «3» (90) и «3» (99); в следующей партии четыре прогона дают «Thought 4: 1» во всех четырёх ' +
       '(dist-0..3.json, 4.0 s). base стабилен «2». => идентичная конфигурация при temp 0 меняет ответ между партиями; ' +
       'даже 2/2 внутри партии не доказывает стабильность, нужны >=N партий с распределением.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write('- Cross-batch drift: same adapter+case gave "3" then "Thought 4: 1" x4 => verdicts not comparable across batches.' + NL)
print('ok')