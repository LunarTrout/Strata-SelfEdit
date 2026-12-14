import io

NL = chr(10)
add = (NL + NL + '## Урок 97. Композиция двух factored-слотов хуже одиночного' + NL +
       'a6bd55dc1e644cc8f6d163b4 (l23 attn_output + l13 ssm_out) на bbeh-hard-mt off/temp 0: pass 0 / fail 2 — word_sorting-0 «Thought 3» (106 токенов), time_arithmetic-0 «[Lily, Emma]» (1577). Одиночный l13 давал time_arithmetic-0 ok (1655) => композиция degradiрует; отвергнута до counted-прогона (стоимость 21119 токенов/152.2 s).' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')