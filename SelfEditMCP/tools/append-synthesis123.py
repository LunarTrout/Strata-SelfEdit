from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 123: протокольная проверка перед дорогим прогоном автоматизирована (2026-12-13)

`tools/protocol_check.py` реализует требование MATH-REVIEW («выпиши гипотезу, уравнение, входы/выход, базовую точку, знак, размерности, единицы, оси агрегации, ожидаемый результат при отсутствии эффекта; проверь крайние случаи, инварианты, утечку, точность, отрицательные контроли; зафиксируй падение до исправления и прохождение после»).

План `tools/plan-l35-ridge.json` → **ok: true** при 15 полях; negative control `tools/plan-bad.json` (split по record вместо task, `tests_passed: false`) → **ok: false** с тремя проблемами; widths 4096→2048 требуют называния projection в уравнении (правка внесена в план, критерий не ослаблен). `tools/test_adapter_math.py` → FAILURES: none.

**Протокол хода:** любой будущий weight-запуск проходит protocol_check и тесты математики до расхода GPU; при провале исправляется метод, а не критерий.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))