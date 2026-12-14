from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Глубокий ресёрч, часть 8: реальные бюджет и границы метода (2026-12-13)

Источники: Takehi/Teoh/Zhang/Khattab «Sparks of Weight-Space Programming» (MIT CSAIL, 2026-11-02); nathanrs/weight-space-lp (writeup); Herring et al. «Targeted Neuron Modulation via Contrastive Pair Search» (2605.12290); QK-Restore (EMNLP 2026); inferencelayer weight_space.rs.

1. **Бюджет вliterature much больше нашего.** Astra правил Qwen3.5-0.8B за **158 ходов, ~16 часов, 50 forward-pass батчей (~64 последовательностей каждый)**; при 10–25 проходах петли «almost не уходили». Вывод: один-два наших прогона на пару не могут подобрать колоночную правку; нужен диагностический бюджет (много префиллов), а не вердиктные прогоны.
2. **Класс эффекта — петли, не способность.** Явно зафиксировано: WSP «fixes loops rather than adding math ability», выигрыш = модель заканчивает то, что уже могла. Нашу цель («устойчивое улучшение на новых задачах») такой правкой не достигается; достижимо — устранение конкретного класса дефектов (повтор-циклы, обрыв, неверная упаковка).
3. **Метод точной правки:** contrastive neuron attribution по pre-hook'ам `down_proj` на последнем токене → SVD/PCA разности активаций даёт unit-norm направление → selection конкретных колонок writer-нейронов → conditional modulation. Это строже нашего «один вектор на выход слоя».
4. **Проверка recall отдельно.** QK-Restore: CoT-SFT калечит дальний recall в гибридах; лечение = вернуть только W_Q/W_K из pre-SFT в retained full-attention слоях, без подбора гиперпараметров, и мерить NIAH как отдельный红灯 (не как代理 всей длинноконтекстной способности).

**Итоговый протокол поколения N+1 (после 8 секций ресёрча):** (a) бюджет диагностики — много префиллов на парах, а не полные trials; (b) мишень — late full-attention слои (у нас QSA 34–39) и колоночные правки `mlp.down_proj`/`attn_output`; (c) направление — SVD контрастных разностей, unit-norm, sign по дефолту модели; (d) критерий — устранение конкретного defect-класса + NIAH/recall-проверка + placebo-replay; (e) цель способности не заявлять.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))