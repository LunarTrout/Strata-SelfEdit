from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 20: агентский аудит и величина разрыва с фронтиром (2026-12-13)

Источники: Aluguvelly «Beating a Random-Direction Bank…» (2026.realm-1.49); Pinto «One Gain Ratio Does Not Identify Potency and Efficacy» (2607.09156); Luo et al. «Represented but Not Used: Value-Policy Dissociation» (2611.10457); Rahn EAST entropic steering; Epoch AI ECI gap; Raschka open-weight lag.

1. **Exact-value audit:** в молекулярной задаче на Llama-3.1-8B **untuned uniform policy тоже beating all random controls** и неотличим от steered; наш direction ранжируется **10-м из 36**, когда controls matched к его construction → «обойти random bank» не доказывает улучшения. Для наших agent-trials нужно вычислять exact success probability legal actions, а не сравнивать с одним random.
2. **Potency vs efficacy:** один gain ratio не идентифицирует ни силу, ни эффективность; dose-response по 8 family×arm cells на 6 моделях показывает, что каждая cell — amplifier на одной дозе и attenuator на другой → **taxonomies amplify/attenuate лишьreported dose**. Наши α-свипы именно это и наблюдали.
3. **Value-policy dissociation:** агенты могут Represented but Not Used значение → правка « znающего» вектора не меняет политику; нужен policy-level гейт (наши вердикты).
4. **Контекст цели:** open-weight lag ~4–6 месяцев (ECI gap ~8 points), time-to-parity не сокращается (+1.3 мес/год) → наш класс Interventions не закрывает этот разрыв; реалистичная цель — устранение дефектных классов и efficiency, что уже зафиксировано.

**Итог:** для любого «win» в agent-классе требуется exact-value/policy-level контроль; иначе результат — ранг внутри banks, а не прогресс.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))