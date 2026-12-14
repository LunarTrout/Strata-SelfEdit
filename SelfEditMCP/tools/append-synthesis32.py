from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 32: MERA/CAST — формализация «предсказать ошибку → вмешаться только при необходимости» (2026-12-13)

Источники: Hedström et al. «To Steer or Not to Steer? Mechanistic Error Reduction with Abstention» (ICML 2025, 2510.13290), код annahedstroem/MERA-steering; He et al. CAST (ICLR 2025, 2409.05907).

**MERA:**
1. Train an **error estimator** p̂(h) предсказывающий ошибку E(a) из активаций; использовать и prediction и weights probe.
2. **Selective steering**: вмешиваться только если оценка ошибки > калиброванного порога α; **адаптивная сила** λ ∝ оценке ошибки; **global abstention** когда сигнал ненадёжен.
3. **Гарантия:** подбор α* даёт `P(Δ_cal(α*) > ε) ≥ 1 − δ` — то есть формальная вероятность того, что вмешательство снизит ошибку больше чем на ε. Это ровно та форма «гарантированно закрывать», которая у нас отсутствует (мы подбираем α по вердикту).
4. Ограничения: linear probes Limited Expressiveness; нужен labeled calibration set; мониторинг по discourse cues даёт false positives/negatives.

**CAST:** condition detection на скрытых состояниях по learned condition direction → при совпадении aplicar behavior transform на behavior layers; на практике `sim(h, tanh(proj_c h))` для предсказуемого поведения; grid search over (layers, threshold, direction) на малом наборе, затем фиксировать.

**Перенос на нас:** наш `answer_margin` — дешёвый прокси ошибки; кандидат должен иметь (a) порог movability (baseline p < 0.9), (b) λ ∝ оценке ошибки, (c) abstention при низком доверии к прокси, (d) калибровку α* на calibration-подмножестве bench-кейсов с заявленной вероятностной гарантией. Это заменяет свип и даёт предсказуемость.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))