import io

NL = chr(10)
add = (NL + NL + '## Урок 54. Воспроизводимость зависит от кейса, не от инструмента' + NL +
       'Три свежие партии адаптера 1cc72cb305afe05a74059de9 (Frobenius 0.005, слой 23) на двух кейсах ' +
       '(bench_measure, effort off, 36.1 s): word_sorting-0 даёт «3» во всех трёх партиях (base — «2»), ' +
       'а time_arithmetic-1 плавает: «unanswerable» → «First» → «unanswerable» (2/3 против 1/3). ' +
       '=> счётный ответ детерминирован под правкой, вердикт unanswerable — нет; сравнения на таких кейсах требуют >=3 партий.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write('- Case-dependent reproducibility: counting answer stable ("3" x3), "unanswerable" verdict flips 2/3 vs 1/3 across batches.' + NL)
print('ok')