from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 5: почему правки плоские — superficial editing и Hydra (2026-12-13)

Источники: Xie et al. «Revealing the Deceptiveness of Knowledge Editing» (2025.acl-long.868); Liu et al. «Balancing Knowledge Updates» (2510.27400); irregularities.org «Self-repair (Hydra effect)»; Zhang et al. multi-hop locate-then-edit (2410.06331); MarginGate/ThinkBrake (2605.30218, 2026.findings-acl.1095).

1. **Superficial editing.** Правки дают near-perfect на conventional метриках, но модель продолжает порождать исходное знание → нужно мерить не только target, а **generation-level persistence**. Наши flat-исходы — это скорее честный случай; наши win×2 без retention — риск superficial.
2. **Hydra/self-repair.** Ablating ранние слои частично компенсируется поздними; удаление головы может уменьшать норму residual → «repair» пассивно. Практический вывод: правка в одном месте почти никогда не даёт устойчивого сдвига; нужен **gate + несколько sites** или вмешательство на side of read-bottleneck.
3. **Multi-hop ищут deep MLP**, single-hop — shallow → классифицировать дефекты по hop-глубине перед выбором слоя (у нас ARC = multi-hop-like packing).
4. **Cheap gates**: MarginGate (top-2 логита) и log-prob margin (ThinkBrake) — дешёвый prefilter до полного прогона; у нас есть `answer_margin`. Использовать как измерительный канал: если правка не двигает margin, генерацию не запускать.

**Обновлённый порядок:** defect-class → hop-depth → attention-layer + aggregator/read-head target → DiM fit → null-space/gate → analytic prediction → margin gate → один полный trial с retention и superficial-persistence метрикой.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))