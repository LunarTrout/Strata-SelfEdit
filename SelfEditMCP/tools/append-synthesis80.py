from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 80: измеренный риск false negatives в наших вердиктах (2026-12-13)

Скрипт `tools/false-negative-audit.py`: в `bench/*.json` найдено **70 кейсов с gold-ответом**; среди ног с вердиктом не-pass (tie/loss/fail/both_failed) **133 содержат gold-строку в content**, 40 — нет → **~77% (133/173)** не-pass ног семантически содержат правильный ответ при строгом сравнении. Примеры: `word_sorting-1` base и candidate (tie), `web_of_lies-1` base (loss), `boolean_expressions-0` base/candidate (tie), `word_sorting-0` base (tie).

**Интерпретация:** наши строгие грейдеры (exact_match по всему выводу) классифицируют как провал ноги, которые дают верный ответ в тексте. Это значит (a) baseline-уверенность завышена, (b) часть «clean failures» — артефакт extraction, (c) любые boost-измерения на вердиктах смещены.

**Действие по правилам проекта:** не менять оракул молча; добавить **объявленную diagnostic-ногу** (relaxed extraction) и сообщать обе цифры; если расхождение подтвердится, вердикт-trIAL интерпретируется как INCONCLUSIVE по содержательной части, а формальный win требует absence of proof, как и раньше.

**Связь с literature:** Ganapaneni (>half correct answers scored wrong), Ye et al. 37k errors audit, inspect-scorer-audit — тот же класс проблемы, измеренный нами локально.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))