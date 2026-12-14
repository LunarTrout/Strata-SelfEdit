from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 28: класс token-efficiency с числами — обязательный baseline (2026-12-13)

Источники: ConciseHint (2506.18810v3); FASTER step entropy pruning (ICLR 2026, 2508.03346); token complexity CoT compression (2503.01141); ConCise (IEEE 11670192).

**Числа:** ConciseHint на Qwen3-4B/GSM8K: **2381 → 1213 токенов (−49%)** при точности 94.81 → 94.74; с AdaP: **2381 → 839 (−65%)** при 94.75; на GPQA-Diamond −45% токенов и **+0.91% точности**. Step-entropy pruning: **80% самых низкосущностных шагов** удаляются без значимой деградации на R1-7B/14B/Qwen3-8B, но на AIME2024 (R1-7B) статический prune теряет несколько пунктов → κ=0.8 фиксирован эвристически. Token complexity: до **60%** сжатия CoT; ConCise: **64.63%** savings в multi-step RAG.

**Смысл для нас:**
1. Эти методы работают на **prompt/decoding уровне**, не требуют адаптеров → они и есть baseline, который должен beating любой compression-кандидат. Наш cost-per-correct baseline по архиву = **16 431 токенов на правильный ответ**; если prompt-level hint даёт −50% при том же вердикте, адаптер не нужен.
2. Значит честная последовательность: сначала измерить prompt-level бюджет-контроль (ConciseHint-style hint, step-entropy prune) на наших bench-кейсах; только затем сравнивать adapter против него в той же метрике.
3. Ограничение переноса: κ и hint-сила зависят от сложности запроса → адаптивная intensity (STU-PID/AdaP) важнее фиксированной; это совпадает с нашим ρ-контрактом.

**Вывод:** класс «меньше токенов» достижим без правок весов; наш вклад должен быть в **defect-class** или в **pre-intervention prediction**, а не в дублирование prompt-hint.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))