from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 76: петля присутствует в наших трейсах — измерено (2026-12-13)

Скрипт `tools/scan-loop-signature.py` по архиву `trials/*/result.json`: проверено **2517 ног**; **268 (10.6%)** имеют ≥10% повторных 8-грамм; median ratio 0.008. Топ: `regression-2048-move-copy-11` base **0.189** (339 повторов), `regression-2048-move-ws-0` candidate 0.152, `copy-10/7/6/3/15/1` в диапазоне 0.131–0.142 — т.е. петля локализована в回归-кейсах 2048-move и встречается на обеих сторонах (base и candidate).

**Соответствие Astra-диагнозу:** у них 85 из 96 problems truncated с ~95% repeated 8-grams → ours 268 ног с выраженным повтором, но lesser intensity; значит класс «looping» у нас присутствует, хотя не доминирует. Ожидаемый потолок от устранения петли — не +40 pp автоматически, а proportional к доле затронутых ног (~10%) и к их вердиктам (нужно сверить: сколько из 268 — fail).

**Требуемый edit:** `mlp.down_proj` слоёв-амплификаторов (у Astra 15/19 из 24). Наши editable tensors — только `attn_output`/`ssm_out` → **MLP-канал недоступен** в текущем lease-каталоге; это внешний шаг (расширение движка/перезапуск), не наш внутренний провал. Альтернативы в той же цели: (a) правки на attn_output для того же класса через измеренный causal отклик; (b) trial-based measurement без весов (prompt-level anti-loop hint) как baseline.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))