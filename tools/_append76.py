import io

NL = chr(10)
add = (NL + NL + '## Урок 76. Критерий подтверждён на втором независимом классе; probe только слой 23' + NL +
       'CAA-класс: pooled difference_norm 1.612532 против пар 3.1289 / 3.14318 (ratio 0.515–0.516), классы mean_norm 5.132083 (pos) и 5.354681 (neg); ' +
       'этот класс ранее в харнессе дал wins 0 / losses 1 / BF 2 ⇒ правило отвергает оба класса до прогонов. ' +
       'Ограничение: probe_activations работает только на resident-слое 23 (blk.7 отклонён, blk.23.ssm_out не editable); editable = 10 attn_output (L3…L39) + 40 factored ssm_out.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')