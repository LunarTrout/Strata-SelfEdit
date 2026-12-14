from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 42: selection-boost без обучения и его граница (2026-12-13)

Источники: Liang et al. CLUE (2510.01591) и «Your Reasoning Model is Secretly a Reward Model» (2026.acl-long.788); «A decodability criterion predicts when hidden-state selection beats majority voting» (2608.17124); Li et al. latent self-knowledge (2026.findings-emnlp.1187); Agarwal et al. uncertainty minimisation (2603.07159); Sangineto latent exploration decoding (2602.01698).

**Факты:**
1. **Selection без обучения работает:** CLUE/ReRM ранжируют 64 кандидатов по hidden-state сигналам и превосходят majority voting на in-domain AIME и OOD GPQA (например Nemotron-1.5B AIME24 top-maj@16 = 70.0% против их выбора), без PRM training; decodability criterion предсказывает, когда selection beat voting.
2. **Граница:** lightweight probe предсказывает **problem-level** решаемость (AUC 0.805/0.853, переносится между датасетами), но **trajectory-level within-problem AUC ≈ 0.5** → probe не ранжирует rollout'ы одного промпта. Наш класс ошибок (переписал правильный ответ внутри одной задачи) — именно trajectory-level → linear probe на activations **не поможет**; нужны другие сигналы.
3. **Exploration collapse:** post-trained LRMs имеют сниженную энтропию финального слоя при высокой промежуточных; temperature sampling перестаёт увеличивать pass@n → **latent exploration decoding** восстанавливает разнообразие; это прямой рычаг для нашего «одна и та же неверная сетка» (self-consistent error).
4. **Uncertainty minimisation:** кандидаты скорятся по average token-wise KL к own predictive distribution (self-certainty), k∈{2,4,8} → дешёвый selection-сигнал без обучения.

**Вывод для boost-плана:** our измеримый путь — (a) latent exploration/entropy restoration при равном бюджете (sampling нога), (b) selection через self-certainty/KL, а не через probe на rollout; (c) adapter-кандидат должен целиться в **trajectory-level** сигнал (strictness direction на delimiters), где probe доказанно слаб.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))