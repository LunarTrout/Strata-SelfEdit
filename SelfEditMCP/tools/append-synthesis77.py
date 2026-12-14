from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 77: Astra-класс primеняем к нам слабо — измерено по вердиктам (2026-12-13)

Скрипт `tools/loop-by-verdict.py`: loop-ноги (≥10% повторных 8-грамм) распределены так — **loss 49**, both_failed **3**, pass 6, fail 1; clean-ноги: fail 294, both_failed 221, loss 256, pass 223, invalid 28.

**Вывод:** наш основной blocker — **clean failures** (515 ног), а не петли; headroom от устранения looping в нашем архиве ≈ **3–4 cells** (both_failed+fail с петлёй). Значит перенос Astra-recepta (+40 pp на их MATH) к нашим кейсам не оправдан как главный путь; он остаётся полезным только если мы целенаправленно создаём loop-кейсы (чего делать не будем: нельзя изобретать тесты).

**Правильное применение находки:** (a) метод и controls (norm-matched random, single-layer isolation, teacher-forcing проверка) — стандартиzwать для любого кандидата; (b) диагностика «петля vs неспособность» как первый шаг при любом провале; (c) требование доступа к `mlp.down_proj` для этого класса — фиксируем как внешний блокер, а не как наш провал.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))