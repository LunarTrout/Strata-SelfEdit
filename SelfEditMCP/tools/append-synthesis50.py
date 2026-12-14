from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 50: MoE-routing mismatch и наша архитектура 4:1 (2026-12-13)

Источники: Zhang et al. RARE (2608.21236): representation engineering на MoE имеет **structural mismatch**; сохранение clean routing substantially восстанавливает steering performance; routing чувствительнее к semantic content, чем к behavioral changes; Ternovtsii & Bilak (2604.14434): causal steering по centroid experts даёт +321% P(target)/−23%, effects compose additively across layers; te Lintelo MASCing (2604.27818); RASET (2605.29708) safety behavior alterable with little routing change; **LinearQuery (yuang-chen/LinearQuery)**: Qwen3.5-0.8B, 24 layers, attention на **3,7,11,15,19,23** (8 query heads, 2 KV heads, head_dim 256, GQA 4), GDN везде остальное — **тот же 4:1 паттерн, что у нашей модели** (у нас 40 слоёв, attention на 3,7,…,39); Circuit Tracing Through Recurrent State (zenodo 24715992): exact attribution graphs для hybrids, freezing GDN queries/keys/write strengths/decay.

**Что это значит:**
1. Наша правка на `attn_output` может возмущать **routing** в MoE → отсюда «harm» и «tie» при малом effect; guard должен включать проверку, что routing drift мал (у нас нет доступа к router logits → прокси: KL/margin и retention).
2. Архитектурная близость к Qwen3.5-0.8B делает результаты LinearQuery/state-trace прямо относимыми: retrieval идёт через softmax attention, GDN держит recurrence; подтверждение нашего правила «content-правки только на QSA слотах».
3. Additive composition across layers работает для expert-centroid steering, но не для наших collide-композитов → различие в том, что они steers activations per-layer, а мы правим веса; OrthoEdit-проекция остаётся обязательной.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))