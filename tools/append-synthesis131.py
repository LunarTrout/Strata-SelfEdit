from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 131: доза — не механизм; перенос не достигнут (2026-12-13)

Два замера на **независимом** инвентаре (`confirm-independent-6`, baseline `905c8fc0…`, 1 pass / 5 fail):
- rate **0.5** (`694d4c6e…`) → первая нога **loss** (`boardgame_qa-1` base pass → candidate fail), early stop, 42.8 s;
- rate **0.1** (`6aa5c6e3…`) → **retention сохранена** (tie, both passed), `regressions 0`, но **wins 0**, 5 both_failed, 165.7 s.

Вывод: доза управляет только риск/инертность, а не появлением эффекта; переносимого улучшения нет. Попытка вырастить банк из этих прогонов: `tools/check-contrast-readiness.py` для `2a34e391`, `bfa22b9b`, `cadf4765` → все `ValueError: Require a clean baseline contrast` → captures по-прежнему недоступны, нужен триал, где adaptive isolation даёт reproducible fail + separate passing control в одном пакете.

**Состояние метода:** измерение теперь дешёвое и informatивное (50–260 s, comparable>0), но direction строится из 4 старых пар, которые не дают сигнала (часть 121) — это и есть главный блокер, а не выбор слоя или доза.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))