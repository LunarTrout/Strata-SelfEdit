from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 38: измерительный контракт boost — Δrel, margin gate, fixed-r доза (2026-12-13)

Источники: openinterp-mcp `steering.py` (control-token normalization); «Measuring Steering Dose-Response and Off-Target Effects» (dose δ(α)=α·r/‖v‖₂·v с фиксированным reference norm r; sham α=0; negative doses тестируют opposite direction); Ravichandran Margin-Gated Intervention (2026.aacl-long.100); Dura et al. Margin Recovery Ratio (2608.22332); Deng et al. Latent-to-Language Transition Gap (2609.21662); Liga & Yu contrastive last-token steering.

**Три правила, которых у нас не было:**
1. **Δrel вместо raw Δ.** `Δrel = Δlogit(target) − mean(Δlogit(control_tokens))`, controls — согласованный набор частотных токенов без семантической связи; если Δrel≈0 при большом raw Δ → это softmax-temperature artifact, а не directed intervention. Наш `answer_margin` измеряет только разницу letters → добавляем control-set нормализацию, иначе «win» может быть температурой.
2. **Margin gate как movability.** `M = log P_E − log P_P` на последнем префилл-позиция; gate fires только при `M < τ`; non-fired примеры получают **zero change by construction** → harm на уже правильныхpredictions структурно исключён. Это формализует наш фильтр saturated/movable.
3. **Доза с фиксированным r.** `δ(α) = α·r/‖v‖₂·v`, где r — одна reference activation norm из construction/validation данных (не пересчитывать); α=0 sham, отрицательные α тестируют opposite direction. Это даёт переносимость между слоями и честное сравнение знака.

**Дополнительно:** Margin Recovery Ratio как decision-level метрика; latent-to-language gap объясняет провалы steering на latent reasoning (наш GDN-канал).

**Итог:** boost-контракт: фиксированный r, α ∈ {−2…+3}, Δrel с control tokens, margin gate τ,paired margin difference как primary metric с заявленным MDE.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))