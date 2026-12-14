from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 36: ReflCtrl — stepwise steering и -43.2% токенов (2026-12-13)

Источник: Yan et al. «Controlling LLM Reflection Efficiently via Representation Engineering» (2512.13979), код github.com/Trustworthy-ML-Lab/ReflCtrl.

**Факты:** существует **reflection direction**, отделяющий reflection-шаги от non-reflection; его активация сильно предсказывает **корректность ответа** → self-reflection регулируется внутренней неопределённостью; `λ<0` подавляет reflection, `λ>0` усиливает; **stepwise steering** применяется только на end-of-step токенах (`\\n\\n`) и при matched token budgets **существенно лучше**, чем steering каждого токена; итог — до **−43.2% reasoning tokens** при сохранении точности; reflection чаще избыточна у сильных моделей.

**Связка с нашим классом:** наши «петли» (переписывание правильного ответа, повторные проверки) — это over-reflection; `λ<0` на step-boundary токенах должно снижать токены без потери вердикта; у нас есть captures на delimiters через план (layer/position), а форма инъекции — renormalized addition (VerifySteer/FR). Значит наш boost-кандидат: reflection-suppression direction на QSA слоте 23/27, α<0, step-boundary positions, оценка по cost-per-correct и retention.

**Ограничение:** step-boundary инъекция требует runtime-гейта; через weight-правку мы получаем diffusive эффект → компенсируем малой дозой и KL-guard, честно фиксируя это расхождение.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))