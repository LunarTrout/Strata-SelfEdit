from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 111: единая доска счёта по бенчам (2026-12-13)

`tools/bench-score.py` агрегирует **per-leg** passed по всем манифестам, сгруппированные по suite. Текущий общий уровень архива: **base 849/1100 = 77.18%** pass, avg 3074 токенов; candidate 808/1101 = 73.39% (агрегат по разным адаптерам — не приписывать одному).

По семействам (base → candidate): `linguini` 31.2% → 75.0%, `dyck_languages` 92.5% → 100%, `hyperbaton` 100% → 100%, `boolean_expressions` 91.7% → 83.3%, `regression` 91.6% → 75.5%, `bbeh-hard-mt` 77.5% → 67.1%, `probe` 27.9% → 31.8%.

**Роль в пайплайне:** целевая величина — **overall pass rate при не-убывающей retention**; каждое улучшение должно поднимать этот счёт и не ронять `regression`/`hyperbaton`. Доска заменяет парные вердикты как основную метрику масштабируемости, а quick_eval даёт быстрые срезы по suite.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))