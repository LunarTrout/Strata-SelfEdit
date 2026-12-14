from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 124: хранённые снапшоты имеют различимую структуру (2026-12-13)

`tools/snapshot-structure.py` по f32-снапшотам (без GPU и без вердиктов): группа 'unknown' — **249 jobs**, mean_norm 8.103, rel_spread 0.3053, **mean pairwise cosine 0.2152**; слои `00-base` / `01-patch` / `02-base` — по 10 jobs, norms ~6.7, spread 0.28–0.30, cosines **0.087–0.090**.

**Вывод:** состояния не параллельны (cosine ≪ 1) и нормы различаются на ~30% → линейная структура есть, измерения пригодны для построения правок; ограничение не в данных активаций, а в **отсутствии меток success/fail** (максимум 5 пригодных контрастных пар, часть 122). Значит путь к сигналу — новые capture-запуски с passing control, а не свип слоёв поExisting снапшотам.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))