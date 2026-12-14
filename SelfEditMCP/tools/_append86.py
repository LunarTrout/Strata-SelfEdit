import io

NL = chr(10)
add = (NL + NL + '## Урок 86. Фактический порог эффекта на сайте L23 измерен из sham/rollback' + NL +
       'Run 5cb861f3 (tokens 1658, position 1500, layer 23 qsa_output): base before_delta_l2 0.0, sham intervention_l2 1.745787029870972, rollback 9.829593381915211; logits max|d| sham 0.8942 / rollback 2.3351; controlled false, все ноги selfedit=off. ' +
       '=> локальный порог признаваемого эффекта на этом сайте ~1.75 (output-space l2); донорский контраст circuit_diagnostic run f583ca95 (pid 4192) оценивается против этого порога, а не против глобального 3.6.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')