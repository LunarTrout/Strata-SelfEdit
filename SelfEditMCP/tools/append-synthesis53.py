from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 53: квантованный noise floor и iso-effect сравнение (2026-12-13)

Источники: «Cosine Similarity Is Not Evidence» (2609.30275): artifacts калибруются на FP, deployed на quantized, и certify'ются scale-invariant статистиками (cosine, correlation, AUROC) **без noise floor**; для DiM split-half floor определяется одним dimensionless числом; «Steering Under Compression» (2609.06473): INT8/NF4 на 4 моделях 7–9B, **sentiment steering survives intact**, iso-effect framework сравнивает capability costs при matched behavioral effect; Study 3 (LessWrong): directions moved representation but not detectably behavior at quantization-matched doses, no frozen direction distinguishable from zero nor from norm-matched random envelope; «Activation Steering under Low-Bit Quantization»: output fidelity alone не гарантирует preservation intervention, объяснение через geometry of quantization error; CHaRS (2610.40055): clustered optimal-transport steering вместо одного DiM вектора; PQI (2503.01901) и OWQ — sensitivity metrics для квантования.

**Что это значит для нас:**
1. Наш DiM на **квантованном** trunk должен сопровождаться вычисленным **split-half noise floor**; без него любой cosine/gain — не evidence. Это прямой дефицит наших «доказательств».
2. Сравнения кандидатов делать в **iso-effect** рамке: мерить capability cost при одинаковом behavioral effect, а не при одинаковой дозе.
3. Study 3 — предупреждение: representation shift ≠ behavior change; наш margin/cost-per-correct primary metric это учитывает.
4. CHaRS (optimal transport по кластерам) — альтернатива одиночному DiM, согласуется с нашим K-кластерным routing из ToA-Steer; при гетерогенных активациях может давать более чистый direction.

**Действие:** добавить в контракт вычисление noise floor DiM и iso-effect сравнение; при необходимости строить direction через clustered OT вместо simple mean difference.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))