import io

NL = chr(10)
add = (NL + NL + '## Урок 98. Шум быстрого контура: длина плавает в 9 раз' + NL +
       '8c8d7e9c на word_sorting-0+time_arithmetic-0 (off/temp 0), два прогона: «3»/55 токенов против «No»/506 токенов (9x), time_arithmetic ok в обоих (1655 vs 1258). ' +
       '=> single-run fastloop не различает длину и сортировочный вердикт; нужны >=2 повтора и эффект выше этого разброса.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')