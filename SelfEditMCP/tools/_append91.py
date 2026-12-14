import io

NL = chr(10)
add = (NL + NL + '## Урок 91. Ранний слой в ~11.8x чувствительнее к подмене строки при своём малом шуме' + NL +
       'run 0b96d408 (1199 токенов, layer 4 ssm_output, позиция 1100): donor_effect.l2 5.0340 против observed_drift_scale_l2 0.4280 (11.8x), rollback 0.2140, logits max|d| 2.1269/1.7022; controlled false. ' +
       'Для сравнения L23 (шум 3.6464) дал эффект 4.6264 = лишь 1.27x => измеряемость выше на ранних слоях, поведенческий перенос не заявлен.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')