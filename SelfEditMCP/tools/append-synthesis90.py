from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 90: тройное подтверждение артефакта извлечения (2026-12-13)

Baseline `bcae6de85338a8f1069b1a46` (cue + три грейдера) для `web_of_lies-0`: `exact_answer` **false** («expected 'no, no, no'»), `contains` **false** («legacy contains: strict final answer required»), `regex` (`\\boxed\{([^}]*)\}`) **true**. Т.е. правильный ответ присутствует в извлечённой форме, а строгие грейдеры его не принимают → вердикт entry остаётся fail.

**Итог:** три независимых способа подтверждают один и тот же факт — (a) boxed match gold True офлайн для всех трёх кейсов; (b) regex grader true в harness; (c) harness-подсказка «Final line matches after unwrapping but full answer fails». Значитbaseline-уверенность на этих кейсах была занижена, а过往 сравнения кандидатов на строгих вердиктах содержат этот смещение.

**Правило на будущее:** любой пакет должен携带 declared extraction grader alongside strict и сообщать обе цифры; promotion по-прежнему требует absence of proof, retention и independence от одного семейства (наши 57 из 80 провалов приходят с word_sorting/web_of_lies).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))