from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 122: потолок верифицированных пар измерен (2026-12-13)

`tools/scan-bank-candidates.py`: всего **12 captures** с preaction-tile; по mode — `missing_singleton_list` 6 (2 tasks), `different_json_unlocalized` 5 (4 tasks), `missing_artifact` 1. Попытка собрать bank из 6 `missing_singleton_list` отклонена штатной проверкой: `ValueError: Use aligned writes` → эти записи непригодны. Значит **максимум 5 пригодных пар** (4 из них уже использованы), что на порядки меньше необходимого (~50 при ρ≈65 по κ-floor) → сигнал на весах из текущих данных недостижим, и это не проблема выбора слоя.

**Альтернатива в той же цели:** 817 projection-каталогов, из них **154 с ≥4 f32-снапшотами** — материал для построения направлений, но без вердиктов (не контрастные пары). Чтобы получить supervision, нужны новые capture-запуски с passing control; без этого любой rank-свип остаётся шумом (подтверждено parte 121: shuffle control лучше правки).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))