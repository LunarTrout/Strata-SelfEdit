from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 100: первый содержательный paired прогон на сбалансированном инвентаре (2026-12-13)

Отправлен candidate-триал **`984491d76d385acdcd32e14f`**: адаптер `7c386bf2e19664d5b79f4884` (L13 seed 293, прежний локальный double-win), bundle тот же `8bb6795e…`, `baseline_id 521f04975657b76f80259f6d` (переиспользование base-ног), манифест `balanced-dual-baseline.json`, wait_seconds 0.

**Зачем:** это первый прогон, где baseline-уверенность известна корректно (extracted 4/6 против strict 0/6) и candidate меряется на тех же шести независимых кейсах; offline извлечение boxed даст содержательный paired сигнал без смещения форматы. Promotion не заявляется заранее: формальный win требует absence of proof и retention.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))