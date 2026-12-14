from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 45: одна линия beating SFT/GRPO в агентском классе (2026-12-13)

Источники: Yang et al. ToA-Steer «To Think or to Act?» (zenodo 24670910): **одна activation direction** контролирует adaptive tool use; PCA-проекция входного representation; achieves highest Acc и лучшие ACT/THINK rates во всех 16 model–benchmark cells; **превосходит prompt-based и static-steering baseline'ы, а также SFT и GRPO, обученные на тех же метках, без parameter updates**; калиброван только на GPQA и переносится на BFCL V4 (4/4 settings). Cho et al. «Tool Calling is Linearly Readable and Steerable» (2605.07990): выбор инструмента несётся одной линией, читаем до выполнения. Chen «Tunable Tool-Call Rates» (2608.25198) и heading-specific steering; ASA (2602.04935): decomposition boundary vs domain-local residuals, tool-use evidence предсказывает вход в boundary но не гарантирует executable schema; SAKIKO (2609.36138): auditing repair vs correction с router-conditioned interventions; CausalFlow (2605.25338) counterfactual repair; BRFP (zenodo 22097453) selective minimal intervention на execution boundary; REFLECT (2606.09071) intervention-supported attribution.

**Что это значит для нашего тезиса:** в агентском классе **одна direction может beat обучение** — то есть boost латентного навыка реален без fine-tuning; ограничение static steering: он двигает ACT и THINK rates в одну сторону, поэтому нужен adaptive/calibrated вариант (ToA-Steer) и router-conditioned gate (SAKIKO).

**Наш план обновляется:** кандидат = одна direction на QSA слоте 23/27 с PCA-проекцией входа, adaptive intensity по confidence, gate по boundary-типу; baseline'ы = prompt-level и sampling diversity+verifier (см. часть 44); метрика = paired margin/cost-per-correct с MDE (часть 37).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))