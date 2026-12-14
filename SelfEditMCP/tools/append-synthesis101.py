from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 101: быстрый цикл итераций создан — 1.1 с на кандидата (2026-12-13)

**Инструменты (новые):**
- `tools/fast-loop.py` — prefill-only цикл без аренды/триала/перезапуска: один base-префикс + один префикс на кандидата через `/v1/selfedit/diagnostic` (`arm="margin"`, `mode="logits"`, descriptor `layer rank left right` в `<job>/output/factored.cfg`). Метрики: argmax/top-change, margin delta, KL(base||cand), cosine; опции `--targets` (точные строки ответов), `--chunk`.
- `tools/calibrate-target-gap.py` — батч-калибровка: gold-vs-wrong gap + полный KL, guard `applied = kl_full > 1e-5`.

**Замеры:** base-префикс 1658 токенов = **1.20–1.34 с**, кандидат = **1.10–1.16 с**; для 3484/4925 токенов 1.8–3.0 с. Четыре кандидата (слои 23/27/27/31) на `word_sorting-0` за ~5 с: KL 0.073–0.128, `d_gap` +0.10…+0.39 (gold-логит растёт сильнее конкурента). Для сравнения полный триал = ~200 с и аренда.

**Найденное ограничение (важно для честности):** на префиксах, которые уже прошли через движок (триал `521f0497`, срезы тех же токенов), **descriptor не влияет** — KL ровно 0 (prompt-cache hit / KV не пересчитывается), т.е. измерение невалидно, а не «правка бесполезна». Guard обязателен: `applied=false` → отклонить строку. Свежие префиксы работают (`word_sorting-1`: KL 0.0023).

**Правило пайплайна:** свип кандидатов делать только на свежих префиксах; результат fast-loop = скрининг-предиктор, promotion по-прежнему требует полного paired-триала с retention и extraction-ногой.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))