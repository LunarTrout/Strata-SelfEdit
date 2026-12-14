from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 12: безразмерная доза и гидра (2026-12-13)

Источники: Heimersheim & Turner (норма экспоненциально растёт, ~1.045/слой в gpt-2-xl); Orrery `steering-strength` (`ρ = |strength|·‖v‖/‖h_L‖`: ≈0.1 gentle, 0.5–1 strong, ≫1 salad); LATENSE (per-layer CAA нормы на Qwen3.5: L6 0.832 → L22 6.311); McGrath et al. Hydra (2307.15771); BasisResearch «Slaying the Hydra» (2610.04017, interaction-aware discovery, *Net* = kill − damage to other tasks); Mahendrakar (большая часть «восстановления» — восстановленная шкала); MDPI Constrained Neural Unit Editing (SSAR/behavior-preserving regimes).

1. **Одинаковый α ≠ одинаковая правка.** Норма residual растёт с глубиной, поэтому фиксированный коэффициент violently сильнее на ранних слоях; LATENSE показывает рост нормы в 7.6× от L6 до L22. Наш свип α по слоям без ρ-нормировки сравнивал разные вмешательства → flat/harm без монотонности ожидаемы.
2. **Правило:** выражать дозу как **ρ** (доля нормы потока) и удерживать ≈0.1–0.3 для content-правок; тогда сравнение между слоями честно, а iso-KL даёт верхний guard.
3. **Гидра объясняет null.** Ablation одного слоя компенсируется другим; direct vs total effect расходятся, late MLP downregulate ML-token → одиночные rank-1 правки систематически гасятся. Вывод: измерять **total effect** (patch активаций с донора), а не только direct.
4. **Interaction-aware discovery** (`Net`) даёт метрику «специфичность»: kill минус damage к другим задачам — ровно наш collateral/retention гейт, но вычисляется на уровне circuit discovery до прогонов.
5. **Matched-effect comparison:** MDPI сравнивает unit sets при одинаковом realized targeted effect и меряет additivity regime → у нас композиты должны сравниваться при равном ρ, а не при равном α.

**Итог:** новый дозовый контракт: ρ = Δ‖/‖h_L‖ ≈ 0.1–0.3, проверка additivity на matched effect, total-effect patch как основной измеритель, interaction-aware *Net* как отбор слоя.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))