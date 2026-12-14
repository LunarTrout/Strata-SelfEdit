from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 55: обязательные измерители — graded response и sign-flip (2026-12-13)

Источники: Mechanistic Validity **Criterion E5 Graded Response**: pass требует **monotonic scaling с intervention strength**, видимые threshold и plateau, минимум **≥7 значений силы**, task metric на каждом; типичный провал — тестирование 1–2 сил; SteerCheck (2608.24335): эффект direction-dependent и signed, при одинаковом KL budget **смена знака меняет исход** → контроль должен включать both signs; reward-lens/response-curve: σ-свип до natural scale слоя даёт ΔS(σ) кривую; EVALSIG MDE gate: «not significant» разрешается через INCONCLUSIVE, если run слишком мал; Card & Henderson (2010.06595): MDE на малых test set'ах скрывает реальные эффекты.

**Наш контракт дополняется:**
1. Для каждого direction fit'а снимать **кривую ответа** (≥7 сил, включая отрицательные) на дешёвой метрике (paired margin / Δrel), а не один α; threshold и plateau должны быть видны — это и есть предсказание результата до полного trial.
2. Sign-flip контроль обязателен: если +d и −d дают одинаковый сдвиг, эффект не directed (temperature artifact).
3. Отчёты печатают MDE; «tie» при MDE ≫ эффекта = INCONCLUSIVE, не отсутствие эффекта.

**Связь:** κ-floor из части 54 + E5 кривая + SteerCheck sign-flip вместе дают трём независимым измерителям, которые отделяют «правка работает» от «правка сдвинула распределение».
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))