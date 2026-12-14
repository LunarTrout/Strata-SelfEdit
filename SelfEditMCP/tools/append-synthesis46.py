from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 46: ToA-Steer — количественное доказательство boost без обучения (2026-12-13)

Источник: Yang, Han, Wang, Hovy «To Think or to Act?» (zenodo 24670910), 4 модели (Qwen3-8B, Qwen3.5-27B, Gemma3-12B, Gemma4-31B) × 4 бенча (MATH, AIME, GPQA, MMLU-Pro).

**Числа:**
1. **Accuracy:** Qwen3-8B prompt 0.598 → ToA-Steer **0.723**; в Table 1 ToA-Steer лучший во всех 16 cells по Acc/ACT/THINK; Qwen3.5-27B GPQA 0.62→0.72, MMLU-Pro 0.74→0.78; Gemma4-31B MATH 0.82→0.87.
2. **Bidirectional gain:** +16 pp на ACT-needed и +9 pp на THINK-preferred одновременно (static steering двигает оба в одну сторону и разменивает классы).
3. **Headroom recovered:** ToA-Steer **36%**, static-best 14%, SFT 3%, GRPO 3%; both-correct группы не затронуты (97.2→97.3) → выигрыш именно там, где решение важно; label agreement при перестроении 97.3–98.9%.
4. **Где живёт сигнал:** THINK/ACT concentration на consistent **mid-late relative depth** во всех четырёх моделях; оптимальная сила cluster-dependent → routing по латентным регионам, а не глобальный m.
5. **Границы:** |m| ≈ 150 → collapse off-manifold (ambe метрики); умеренный диапазон даёт гладкий control; magnitude выбирается по **held-out accuracy** на probe-Cluster'ах (PCA + K-means на decision-token representation).

**Почему это центральный результат для нашей цели:** одна direction с per-cluster знаком и силой beating SFT/GRPO на 33 pp headroom — то есть **boost латентного решения реален без обучения**, иour класс (agent trials с tool/verdict решениями) структурно идентичен ToA-Eval: ACT = tool-fixes-error, THINK = tool-corrupts-answer.

**Наш контракт-перенос:** (a) собрать direction из контрастных completion-пар на decision token; (b) PCA+K-means routing по hidden states; (c) magnitude grid с выбором по held-out accuracy; (d) слой = mid-late relative depth (у нас QSA 23/27); (e) guard: не выходить в off-manifold зону (ρ/KL); (f) baseline'ы: prompt-level и static ±m.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))