from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 3: circuit «distributed write / concentrated read» (2026-12-13)

Источник: Li «Models Take Notes at Prefill» (2606.17107), репликация на Llama-3.1-8B/Qwen3-8B/Gemma-2-9B/Mistral-7B; плюс EMNLP 2026 findings 2061 (attention recalls, recurrence controls в Qwen3.5/Falcon-H1).

**Что измерено:**
1. Вывод пишется в KV-кэш **на aggregator/delimiter токенах после изменяемого поля**, mid-to-late слои; **attention — основной writer** (0.42–0.92 в разных семьях), MLP — остаток.
2. Читается **малым набором late read heads** (12 heads: 0.72–0.82 recovery; random heads ≈0) — узкое горлышко на стороне чтения.
3. Note пишется за **~12 слоёв до момента commitment** (depth 0.31–0.39 против 0.73–0.77) → правки в early/mid слоях приходят слишком поздно/не туда; commitment late.
4. **DiM-направление на aggregator residual** (fit leave-one-scenario-out) переносит вывод: 0.22–0.23 recovery, ≈25× случайного 1-D направления (0.01). → наш rank-1 DiM **по форме правильный**, но мыapply его к GDN-слоям и без aggregator-позиции — поэтому flat.
5. Кодирование избыточно: SAE-фича декодирует AUC=1.0, но clamp одной фичи даёт ~0; нужны top-3/10/30 (0.30/0.50/0.54) → один rank-1 вектор — уже верхняя оценка, не полное вмешательство.

**Что это меняет для нас:** кандидат должен (i) стоять на late full-attention слое, (ii) направляться по DiM с fit'ом на heterogeneous парах и leave-one-out, (iii) целиться в aggregator-позиции (delimiters) или в read-head bottleneck, (iv) доза калиброваться как доля эффекта single-site patch, а не как α из свипа. Our L5/L13/L22/L37 правки — вне этого circuit.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))