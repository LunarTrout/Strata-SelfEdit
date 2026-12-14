from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Глубокий ресёрч, часть 15: контрольные правила (2026-12-13)

Источники: Ramdas/Barber/Candès «Permutation Tests Using Arbitrary Permutation Distributions» (2023); agent-loom fault-localize; git-replay; agentfootprint localize-context-bug.

1. **Permutation-тест валиден при любой распределительной гипотезе** — можно мерить значимость структуры правки случайными перестановками без дополнительных допущений; это усиливает контроль «структура важна».
2. **Правило честности:** ranking — догадка, ablation — доказательство; отчёт обязан помечать режим (`correlational` vs `causal`) и не выдавать одно за другое. Тест должен **падать** до правки: если «провал» не воспроизводится, replay останавливается с «could not reproduce», а не выдумывает фикс.
3. **Локализация:** earliest error/divergence wins; гипотеза обязана ссылаться на `output_ref` или `error` из записи трейса; реплей от подозрительного шага, а не полный blind restart.

**Финальный чек-лист адаптера:** (i) воспроизведённый дефект через replay; (ii) LAP/A_lin фильтр слоя; (iii) closed-form direction из механизма, нуль-гейт/нуль-пространство; (iv) predict_logit_shift до генерации; (v) controls: size-matched random + permutation + KL на нетронутых позициях; (vi) preregistered эффект (McNemar/Holm) и retention-нога; (vii) честная метка correlational/causal.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))