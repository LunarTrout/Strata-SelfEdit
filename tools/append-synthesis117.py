from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 117: adapter_builder работает на реальных данных и дал честный负 результат (2026-12-13)

`tools/adapter_builder.py` (CLI `audit` / `build`) переиспользует `evolution.get_bank`, `evolution.factors`, `state_screen.snapshot`, `decision_audit.inspect` — ничего не задвоено и не применено к редактору.

**Audit на 4 реальных замерах** (`af7abce4…`, `b25a78ad…`, `b8f61c4d…`, `ba4d4618…`): единый mode `different_json_unlocalized`, **4 разных dev-источника**, ветви source/donor/protected, runtime сверен с leader, parent null → `usable_for_build: true`.

**Build (ridge, rank 1 и 2, rate 0.1, слои 23/27/31):** train residual 0.061–0.102, но **LOO residual ≈ 1.001 при контроле той же нормы ≈ 0.999** → правка на исключённом источнике **не лучше случайной**; protected distortion 0.0 по 4 замеренным состояниям. Вывод: на этих парах rank-1/2 не обобщается; нужно менять источник пар или место измерения, а не перетасовывать слои.

Артефакты: `tools/builder-build-1.json` (ridge r1), `builder-build-2.json` (blend r1), `builder-build-3.json` (ridge r2). Отчёт содержит leader/runtime/sources/параметры/прогноз до теста/контроль/стоимость.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))