import io

NL = chr(10)
add = (NL + NL + '## Урок 90. answer_margin не воспроизводим на идентичном входе' + NL +
       'Два вызова на том же файле: A 16.1297 vs 16.6517 (Δ0.522), C 13.3685 vs 14.5519 (Δ1.183), margin 0.8648 vs 0.992, ranking C/D переставлены; top A устойчив. ' +
       '=> порог различимости критерия ≥ ~1.2 логита; мелкие вмешательства этим инструментом не分辨имы.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')