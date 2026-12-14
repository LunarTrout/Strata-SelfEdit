from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 61: рецепт on-policy пар и легальный источник verbose/concise (2026-12-13)

Источники: Luo «Watch the Model Think: On-Policy Extraction of Activation Steering Vectors» (2602.14143); PhillipsLab/conciseness_verbosity_contrast (HF dataset); steerkit v0.3.0 (`group.generate_pairs(model, max_pairs_per_concept=30)`); CAA (2312.06681): пары «same question, different ending answer»; ACL 2026 findings 1828: DiffMean vector из активаций **на последнем post-instruction токене**, verbose/concise CoT — distinct regions.

**Рецепт ROAST (offline, кроме инъекции):** (1) n rollouts на вопрос, читать h на последнем токене; (2) verify и split R+/R−, отбрасывать вопросы с пустой стороной; (3) агрегировать — difference of means внутри вопроса → unit normalize → average по вопросам → normalize; (4) при инференсе добавлять αv per layer. Нет trained probes/masks/per-input tuning.

**Легальный источник пар:** `PhillipsLab/conciseness_verbosity_contrast` — public dataset с минимальными парами verbose/concise (поля question/neutral/answer_matching_behavior), т.е. **не需要同合成**: мы берём готовые публичные пары, что соответствует правилу «не изобретать кейсы». Плюс steerkit даёт генерацию до 30 пар на концепт.

**Наш путь:** 50 пар = public concise/verbose датасет + on-policy rollouts наших bench-кейсов; direction = ROAST-агрегация; измерение через paired margins (`answer_margin` работает) и cost-per-correct; применение — QSA слот 27 с magnitude grid.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))