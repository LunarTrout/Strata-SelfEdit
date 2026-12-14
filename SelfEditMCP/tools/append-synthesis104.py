from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 104: корректный быстрый путь найден — 46 с на пару с квитанцией proof (2026-12-13)

Триал `89ffe21f7d98d6ab2df9708c` (адаптер `005a14e1…`, состав **27+35**, baseline_id `aa9be079…`, bundle `76a44037…`): **46.2 s на 2 кейса**, `lease_overhead_s = 0.032`, `proof_source: engine`, на каждой ноге **`adapter_proof {base:["off"], candidate:["005a14e1…"]}`** → это квитанция фактического применения полного состава, в отличие от fast-loop (где применение не подтверждено). Значит итерационный бюджет «кандидат против base» = ~45 с, без перезапусков и без переключения редактора.

**Почему вердикт both_failed не оценивает кандидата (`tools/peek-proof-pair.py`):**
- `web_of_lies-0`: gold `'no, no, no'` есть в `\boxed{}` на **обеих** ногах → строгий `exact_answer` падает по извлекаемости (cue сработал, target не менялся).
- `boolean_expressions-0`: обе ноги упёрлись в **budget wall 1600** (last line обрезана) → формальный провал, содержательного сигнала нет.

**Вывод для пайплайна:** каждый пакет должен иметь бюджет ≥8192 и declared extraction-ногу; иначе вердикт неинформативен и кандидат остаётся INCONCLUSIVE. Кандидат пока **не подтверждён и не опровергнут**.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))