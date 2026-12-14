from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 63: observability ≠ controllability — прямое объяснение наших null (2026-12-13)

Источники: «Understanding Abliteration» (hackingdream): layer 26 имеет **наибольший representation margin 71.27**, но инъекция туда почти не меняет длину ответа; layer 16 с margin 33.42 даёт **сильнейший causal эффект**; Panopticon: calibration по probe d′ оптимизирует читаемость, не эффективность инъекции; «Sweep Less, Steer More» (2611.01496): d′ — надёжный прокси для некоторых behaviors, но hallucination сильно отстаёт от лучшего слоя; SEAL: лучшие слои mid-to-late (L20 для малых, L55 для QwQ-32B), α=1.0, композиция S = H̄_E − H̄_RT; ThinkEdit (2025.emnlp-main.861): weight editing против overly short thinking; CATS (AAAI 40): token-level category-aware steering, avg compression 25%.

**Вывод:** наш свип выбирал слоты по readable/verdict-сигналу — это ровно та ошибка, которую literature называет known limitation. Правильный измеритель — **causal effect при injection**, а не margin/probe. У нас единственный доступный causal измеритель — paired generation trials и `answer_margin` на реальных промптах; значит кандидат должен выбираться по измеренному causal отклику (E5 кривая), а не по decodability.

**Практическое следствие:** для compression-класса берём mid-to-late QSA слот (23/27) с α=1.0-аналогом в ρ-единицах и композицией «suppress reflection + transitions», а не maximal-margin слой.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))