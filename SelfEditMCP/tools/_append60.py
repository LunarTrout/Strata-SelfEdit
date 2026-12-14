import io

NL = chr(10)
add = (NL + NL + '## Урок 60. Пер-кейс критерий вместо агрегатного счёта' + NL +
       'tools/per-case-diff.py сравнивает candidate-строки с детерминированной base-линией: для 1121f762396e8a28460b0e58 все шесть кейсов ' +
       'answer_match=False (base_ok=True → cand_ok=False на boolean_expressions-0, time_arithmetic-1, word_sorting-0); ' +
       'для batch-0/1 мягкого адаптера time_arithmetic-1 даёт True в batch-0 и False в batch-1 ⇒ совпадение зависит от партии. ' +
       'Вывод: агрегатный pass/fail маскирует разные ошибки; критерий — пер-кейс match с учётом партии.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write('- Per-case criterion (tools/per-case-diff.py): aggregate pass counts hide different errors; match is batch-dependent.' + NL)
print('ok')