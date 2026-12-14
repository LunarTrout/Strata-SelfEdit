from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 126: отправлен трёхветровой форк ради supervision (2026-12-13)

Оракул `probe-0` взят из его собственного submission (`workspace_tests` с tests_code); base-ноги того же триала: `probe-0` fail, `probe-1` fail, **`protected` pass** → существующий passing control, то есть потенциальный clean contrast.

Отправлен `fork_workspace_trial` на `00140783b54867140cf5b66a / probe-0`, checkpoint 1 (событие `write answer.json`), branches: `observed` (точный архивный префикс), `intervention` (files-правка task.json с проверкой cell против read-наблюдения), `control`; у всех — независимые `workspace_tests` graders; max_tokens 4096, effort xhigh → **`67fe3965f9b989157ad49722`**, bundle `12a775d6…`, статус queued.

**Зачем:** это единственный путь к достаточному числу контрастных замеров (нужно ~50, есть 5); без меток success/fail любой rank-свип остаётся шумом (часть 121). Результат будет прочитан в следующем ходе; отправка не является результатом.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))