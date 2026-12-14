import io

NL = chr(10)
add = (NL + NL + '## Урок 95. Factored l13 в харнессе нейтрален и дорог: 21119 токенов / 152 s' + NL +
       '3aaca692d1596dbf98f13cde (8c8d7e9c, artifact 8613de95, bundle 9f670af0): wins 0, losses 0, ties 2, both_failed 3, comparable 2, base_generated 5/reused 0, tokens 21119, 152.2 s. Прогноз «ties/BF» сбылся; быстрый контур (3 pass/1 fail) сигнала не дал. ' +
       '=> пять кейсов в counted-харнессе стоят ~20k токенов и ~2.5 минуты, поэтому отсев обязан оставаться пред-прогонным (per-site порог + равномощный контроль).' + NL +
       '- В `docs/CAUSAL-PILOT-SYSTEM.md`: counted-прогон 5 кейсов = 21119 токенов / 152 s; нейтральные правки costing this are rejected pre-run.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add[:add.find(NL + '- В `docs')])
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write(NL + '- Cost of a counted 5-case paired trial measured at 21119 tokens / 152.2 s; neutral edits (0 wins, 0 losses) must be rejected pre-run.' + NL)
print('ok')