import io

NL = chr(10)
add = (NL + NL + '## Урок 71. Повторных независимых триалов на идентичном входе не существует' + NL +
       'Кэш привязан к case_key (engine_started + кейс): реплика bundle с новой идентичностью вернула base_reused=1, tokens_spent 0, ' +
       'verdict fail без генерации; переименование name/note не создаёт второго сэмпла. => парные сравнения на одном входе возможны только ' +
       'через разные кейсы или через перезапуск движка (запрещено без действия пользователя). Практическое следствие: гейт отсева должен ' +
       'требовать agreement нескольких независимых кейсов, а не повторов одного.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write('- No second independent sample on identical input: cache keyed by case_key; replica returned base_reused=1, tokens 0.' + NL)
print('ok')