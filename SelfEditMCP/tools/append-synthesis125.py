from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 125: схема capture-форка изучена — путь к supervision определён (2026-12-13)

`paired_states.collect` требует триал с clean contrast (`contrast_cycle.mine` → `fit_ready`, matched pair + control), поэтому новые пары нельзя получить без ветвевого запуска. Схема `trajectory_tools` прочитана: branches обязаны содержать ровно один `observed` (без files/observation), ≥1 `intervention` и ≥1 `control` (`fresh_replay: true`), каждая веть — `files` (relative path → replacement text), опционально `observation` (только после записанного toolResult), и **обязательные независимые graders** (`oracle` опционален); driver `pi_workspace` при native trajectory, `capture_checkpoints: true`.

Доступный чекпоинт: `00140783b54867140cf5b66a / probe-0`, checkpoints [0,1,2], событие на checkpoint 1 — `write answer.json`; proof сейчас `off` (родитель baseline). Следующий шаг: собрать fork с graders `workspace_tests`/`exact_answer` по оракулу кейса и снять пары → это единственный путь к достаточному числу контрастных замеров (нужно ~50, есть 5).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))