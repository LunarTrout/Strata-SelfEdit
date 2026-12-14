from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 49: наш headroom-инвентарь из архива (2026-12-13)

Скрипт `tools/headroom-cells.py`: cells по архиву — tie 678, loss 162, **both_failed 134**, win 130, budget_wall 4, invalid 3, error 1; both_failed распределены по **106 trials**, топ-кейсы: `transition-a` (36), `state-step-59` (6), `transition-b` (6), `probe-1-r0..r3` (14 суммарно), `retained` (5), `state-step-43` (4), `web_of_lies-1` (3), `word_sorting-1` (2), `linguini-0` (2), `pipe-rev` (2), `arc-r0/r1` (2).

**Как использовать:** both_failed = клетки, где и base, и кандидат не решают → это единственный инвентарь, где boost-класс может показать fail→pass. tie/loss клетки не дают headroom по определению. Значит наш следующий прогон должен брать кейсы из этого списка (transition-a/state-step-* — наши workspace-задачи; web_of_lies/word_sorting/linguini — BBEH), а не случайные 4–7.

**Оgranicение:** 36 из 134 приходят на один кейс `transition-a` → перекос; нужен баланс по family, иначе один дефект определяет вердикт (наше прежнее правило «≥4 информативных пары»).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))