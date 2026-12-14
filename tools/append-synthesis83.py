from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 83: false negatives подтверждены harness'ом и измерены (2026-12-13)

**Доказательство:** diagnostic baseline `c6ef6cdb2d4dea5115a3e0d8` (3 кейса, 50 s, 8065 токенов) дал три fail-ноги, и все три содержат gold в тексте: `boardgame_qa-0` gold 'disproved' — tail «Hence the statement is **disproved**»; `web_of_lies-0` gold 'no, no, no' — reasoning со всеми тремя; `word_sorting-1` gold — длинная последовательность, tail содержит её. Harness сам выдал next_check: **«Final line matches after unwrapping but full answer fails. Audit official parser offline before retrying.»**

**Код грейдеров** (`trials_runner.py:154–190`): `exact_answer` = `normalize(output) == normalize(expected)` (строгое сравнение всего вывода); `final_line` = `normalize_answer(answer_line(output))`; `contains` = `research.strict_answer(...)`. SUPPORTED_GRADERS включает оба relaxed варианта → **наш диагностический прогон корректен**: добавлен второй grader `final_line` alongside `exact_answer`, target/оракул не менялись.

**Новый baseline отправлен:** `cedeea97d4c3d3e031c8cfe3`, bundle `61996559…`, dual graders, wait_seconds 0.

**Следствие для всех прошлых вердиктов:** часть «clean failures» — extraction артефакт; до получения цифр dual-прогона любые сравнения кандидатов на вердиктах остаются INCONCLUSIVE по содержательной части. Это подтверждает правило EVALUATION.md «чинить тест, а не винить модель».
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))