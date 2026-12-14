import io

NL = chr(10)
add = (NL + NL + '## Урок 79. Метрика гейта воспроизводима <1%: verdict устойчив' + NL +
       'Повторный probe тех же 5 поз-промптов (blk.23.attn_output): mean_norm 5.126446 против 5.132083 (Δ 0.005637, 0.11%); pooled difference_norm 1.60543 против 1.612532 (Δ 0.007102, 0.44%). ' +
       '=> REJECT-вердикты не шум измерения; нужен класс внутри одного кейса, потому что межкассовые различия доминируют.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')