from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 132: контраст достигнут внутри одного форка (2026-12-13)

`e629fae404cee9fe0f144435` (workspace, checkpoint 2, оракул выверен вручную): **obs fail** (2262 токенов, 26.2 s) против **inter pass** и **ctrl pass** (20 токенов, 5.0/0.26 s) → на одинаковом префиксе есть различающиеся исходы, т.е. наблюдаемый контраст существует. files-правка `move.py` с chained-merge багом в intervention не сломала ногу (модель восстановила корректную реализацию), а obs-ветва упала на неверном эталоне своей фикстуры.

**Что всё ещё блокирует банк:** `tools/check-contrast-readiness.py` для `e629fae4` и `34dc23ce` → `Require a clean baseline contrast`; попытка отправить candidate-пару на этом bundle отклонена штатно: «a capability bundle needs at least one held_out case». Значит путь к supervision: пакет с **held_out** кейсом + workspace capture_checkpoints + адаптер, дающий isolation; только тогда `mine`/`collect` выработают пары.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))