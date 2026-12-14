from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 112: перенос НЕ подтверждён — bbeh23 дал reject (2026-12-13)

Тот же адаптер `c3b76930ba8983be87fe46a0` на независимом семействе `quick_eval(bbeh23)`: job `59791f86…`, 268.2 s, **wins 0 / losses 2 / ties 2 / both_failed 2**, `verdict: reject`, `stop_reason: early_stop_losses`. Конкретные потери: `disambiguation_qa-0` (base pass '(F)' → candidate '(E)'), `dyck_languages-0` (base pass '11' → candidate '19').

**Вывод:** 2 wins на bbeh-hard **не масштабируются** — это локальный/случайный эффект, а не способ. Значит доска (`tools/bench-score.py`, overall base 77.18%) и правило «retention не убывает» обязательны: кандидат продвигается только если поднимает overall pass rate **и** не роняет regression/hyperbaton/dyck.

Метод-итог: pre-flight калибрует дозу/знак/канал (быстро), quick_eval даёт срезы по suite (~80–270 s), но решение принимает перенос на независимом наборе — иначе прежние «wins» остаются нерепродуцируемыми.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))