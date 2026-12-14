from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Глубокий ресёрч, часть 13: запись Claims и сравнение форм правок (2026-12-13)

Источники: MIR-1 «Model Intervention Records: A Conformance Test for Weight-Space Claims» (zenodo 24342471); Yang et al. «Writing Weights or Training Them?» (2611.27089); Bajaj «Compile, Learn, or Both?»; wspbase/wspflow; jacksonjp0311-gif/WeightBridge (`weightbridge.patch.v1`, sparse edit + base_sha256).

1. **MIR-1 требует три обязательных компонента в записи intervентии**, включая то, что **должно было не измениться**; два точных отчёта об одной правке могут расходиться, если ни один не фиксирует preservation-требования. Наш журнал должен нести preserve-спецификацию (какие навыки/метрики считаются protected) рядом с эффектом.
2. **Перенос лучше по формулировке, чем по комбинациям.** У WSP/LoRA адаптеры держат новые wording лучше, чем новые комбинации элементов входного пространства → наши тесты должны отдельно мерить перефразировку и новые комбинации правил.
3. **Формат патчей.** WeightBridge: sparse JSON-патч с `base_sha256` (проверка родителя); wspflow: ~13 KB `.safetensors`, применимый за секунды на CPU. Наша обратимость должна быть такой же: хэш родителя + sparse дельта, а не пересборка адаптера.
4. **Комбинация compile+learn иногда нужна.** Bajaj: WSP helps, but breaks specific things; комбинация с LoRA лучше чем каждая по отдельности — то есть при limited бюджете точечная запись + минимальная подстройка сильнее чистой записи.

**Итог окна ресёрча (13 секций):**ours цикл должен стать «LAP → mechanism locate → closed-form колоночная правка в нуль-гейт/нуль-пространство → predict_logit_shift → random-size control + KL → preregistered эффект и blind-оценка → retention». Each шаг проверяем аналитически до дорогого прогона; это и есть путь к предсказуемым адаптерам вместо свипа вердиктов.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))