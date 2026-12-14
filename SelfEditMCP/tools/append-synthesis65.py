from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 65: RARE — проекция в null-space router для MoE (наша семья моделей) (2026-12-13)

Источник: Zhang et al. RARE (2608.21236); 6 open-weight MoE: DeepSeek-V2-Lite, Mixtral-8x7B, Phi-3.5-MoE, Phi-mini-MoE, **Qwen3-30B-A3B**, GPT-oss-20b.

**Метод:** sufficient condition для сохранения router logits — `R_ℓ δh_ℓ = 0`; ортонормальный базис row space `Q_ℓ`, проектор `Π⊥ = I − Q Qᵀ`, инъекция `h' = h + Π⊥ u`; плюс runtime correction на downstream protected layers (`h̃ = h⁰ + Π⊥(h' − h⁰)`) чтобы подавить propagated drift. **Пять estimator'ов**: MeanDiff, Probe (boundary normal с conservative displacement), LowRank (top-r singular vectors), LDA (pooled within-class covariance preconditioning), **AffineGaussian** (whitening-recoloring, лучший по consistency).

**Результаты:** harmfulness ASR 53.3% при MMLU 67.8%; **TruthfulQA MC1 41.0% → 58.6%**; **CounterFact efficacy 16.8% → 96.3%** — превосходство над RepE и над expert-level baseline'ами (SAFEx, SteerMoE), которые ломают native routing.

**Перенос на нас:** наша модель — MoE (Qwen4-35B-A3B) → наши правки на `attn_output` содержат router-visible компоненты → отсюда гашение эффекта (наши tie/harm). Практические следствия: (a) использовать LDA/AffineGaussian вместо чистого MeanDiff; (b) проектировать direction в подпространство с минимальным влиянием на routing (у нас нет router weights → прокси: LDA по pooled covariance captures); (c) измерять routing drift через KL на нетронутых промптах как guard; (d) ожидать больших эффектов только при routing preservation.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))