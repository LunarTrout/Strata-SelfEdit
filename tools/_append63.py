import io

NL = chr(10)
add = (NL + NL + '## Урок 63. Неполнота списка — количественно различимый класс ошибки' + NL +
       'tools/list-completeness.py: base word_sorting-0 missing=0 extra=0 ok=True (три файла); word_sorting-1 у base missing=24 extra=2 и missing=2 extra=0; ' +
       'кандидат 1121f762 — missing=1 extra=1 (ws-0), missing=24 extra=1 (ws-1). => доминирует неполнота (2–24 отсутствующих элементов), критерий пер-кейсов.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')