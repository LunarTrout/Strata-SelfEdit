from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 62: подтверждение источника пар (2026-12-13)

`PhillipsLab/conciseness_verbosity_contrast` (HF) проверен напрямую: содержит для каждого вопроса **три варианта ответа** — verbose (несколько предложений), concise (одно-два), medium; темы — общие QA (RAM vs storage, CPU vs GPU, overfitting, binary search Big-O, HTTPS, gradient descent, NoSQL, idempotency, cache, stateless HTTP, race condition, blockchain, supervised/unsupervised, RL, CV, API, MT, Python vs Java, federated learning, encryption, public-key, digital twin, recommender systems, homomorphic encryption, NN learning, photosynthesis, Rayleigh scattering, black holes, entropy, entanglement, tides, weather/climate, vaccination, greenhouse effect, evolution, vacuum fall, relativity, Newton's laws, dark matter).

**Пригодность:** это **публичный** источник минимальных verbose/concise пар (meaning preserved, length varies) → соответствует правилу «не изобретать кейсы»; ограничен тем, что темы — общие QA, не math/ARC, поэтому он годится для **compression-класса** direction, но не для defect-class; для ARC-класса нужны on-policy rollouts наших bench-кейсов (ROAST-рецепт) с verify-split R+/R−.

**Итог окна:** источники пар подтверждены; измерительный путь (`answer_margin`, cost-per-correct) работает; блокер — per-layer scan; контракт boost зафиксирован в частях 52 и 61.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))