from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 9: замер квантового масштаба наших правок (2026-12-13)

`measure_weight_slice blk.23.attn_output.weight` (rows 0–15 × cols 0–511): quant **Q5_K**, rms **0.0294**, min −0.1698, max 0.5193; artifact `trials/projection/b154a1d1….weights.f32`.

**Что это значит:** правка, заданная как доля выхода ||y|| (α=0.05 при s≈1.0–1.7 даёт перемещение ~0.05–0.085 в units residual), сопоставима с шагом кванта ~0.01–0.03 на этих весах, но **напрямую не проверяется round-trip**: наша форма — проекция выхода, а не изменение整数 weight'ов. Практический вывод: дозовые окна 0.025–0.05 лежат в зоне, где либо правка переживает requant, либо сводится к шуму; это объясняет, почему α-свип давал flat/harm без монотонности и почему нужны **controls** (size-matched random + permutation) прежде, чем говорить о «работает».

**Правило на будущее:** перед прогоном фиксировать dose в двух единицах — доля ||y|| и ожидаемое изменение на выходе (прогноз логита) — и требовать, чтобы оба превышали noise floor контролей.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))