from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 118: rank-свип builder'а — одиночная правка лучше составной (2026-12-13)

`tools/adapter_builder.py` расширен свипом рангов (`--ranks`) и прогнан на тех же 4 верифицированных парах (слои 35/7/39, rate 0.1, ridge):

| layer | rank | LOO residual | norm-matched control | train residual |
|---|---|---|---|---|
| 35 | **1** | **0.99605** | 0.99785 | 0.03566 |
| 35 | 2 | 0.99859 | 0.99885 | 0.06187 |
| 35 | 3 | 0.99930 | 0.99939 | 0.07546 |
| 7 | 1 | 1.00100 | 0.99983 | 0.06706 |
| 39 | 1 | 1.00244 | 0.99946 | 0.04018 |

**Вывод:** единственный конфигурация, где перенос beating контроль — **rank 1 на layer 35**; рост ранга ухудшает LOO (переобучение на 4 парах). Это отвечает на требование BUILDER-01 «сравни лучшую одиночную и составную правку при равном бюджете»: составная (выше ранг) не лучше. Артефакт `tools/builder-build-6.json`.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))