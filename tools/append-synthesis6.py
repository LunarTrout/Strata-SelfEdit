from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 6: квантованный бюджет правки — почему малые α физически не живут (2026-12-13)

Источники: greglechin `heretic_export.py` (qwen4exp), «Shall I Uncensor Thee Now or Later? Abliteration and Quantization» (2612.06673), abliterix `fp4_repack.md`, CACHE-UK (2607.28292).

1. **Правка должна быть rounded в сетку кванта, а не добавлена к整数м.** Формула: `q = clamp(rint(w/s) + Δ/s, 0, 15)` на базовых scales; добавление `round(dequant(base)+edit)` теряет **13%** правок, где edit меньше половины шага → наши α=0.025 могут просто не существовать в IQ3_XXS/Q4_K.
2. **Нижняя граница дозы ≈ половина квантового шага** на целевой группы; сверху — если правка уходит за ~8.5 шагов scale, нужна пересборка scales (и это уже другой уровень вмешательства). Значит рабочая доза должна быть задана **в единицах шага кванта**, а не в долях ||y||.
3. **Сильные правки выживают квантование** (MPOA/abliteration: update по subset tensors `down_proj`, `attn.o_proj`, `mlp.down_proj`), слабые — исчезают; gradient-unlearning spread по миллиардам параметров ниже bin width (47–828×) → не переносится. Вывод: наш rank-1 на проекции должен быть **достаточно крупным и локальным**, но с zero-gate/preservation для safety.
4. **Stability-aware editors** (CACHE-UK) специально строятся под sequentially updated quantized models → аналог для нас: перед проджением адаптера проверять, что правка переживает requant (round-trip) и не «сваливается» в нуль.

**Практический шаг:** вычислить для целевого tensor `s` (scale группы) и задать α так, чтобы `Δ/s ≥ 0.5`; замерить round-trip loss до прогона.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))