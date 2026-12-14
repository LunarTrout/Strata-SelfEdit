from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 109: pre-flight оценщик адаптера без прогонов (2026-12-13)

`tools/preflight.py` отвечает «стоит ли тратить прогон» аналитически: канал (QSA slot против GDN `ssm_out`, который физически пуст для content), **dose ratio** = ‖left‖·‖right‖ / rms весов этого тензора с полосами inert(<0.05)/gentle(0.05–0.3)/strong(0.3–1)/destructive(>1), знак, cosine к закрытым directions, квантованный floor.

Замеры резидентного trunk: `blk.27.attn_output.weight` rms **0.03094** (Q4_K, slice 64×512, artifact `766f4ab9…`), `blk.23.attn_output.weight` rms 0.0294.

Результат на 8 старых proposals: большинство = **SKIP (GDN-канал)** или **RE-FIT (доза вне полосы)**; один пример `0e2c105c…` даёт ratio **5.85 → destructive**, что объясняет прежние harm-вердикты. Новый negative-child `neg-half-l27` = ratio 0.707 (strong) → «PROCEED one confirmed pair».

**Правило пайплайна (быстро, без бенчей):** кандидат проходит pre-flight до любого прогона; отбрасываются GDN-каналы и дозы вне 0.05–0.3; знак — отрицательный по эмпирике части 108; после этого — ровно одна подтверждённая пара (retention + стоимость), не свип.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))