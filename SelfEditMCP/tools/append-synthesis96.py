from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 96: сбалансированный diagnostic-пакет отправлен (2026-12-13)

Манифест `trials/manifests/balanced-dual-baseline.json` (`tools/make-balanced-dual-manifest.py`): **6 кейсов из разных семейств** — `word_sorting-0`, `web_of_lies-1`, `linguini-0`, `dyck_languages-0`, `boardgame_qa-0`, `time_arithmetic-0`; prompt + объявленный answer cue; grader `exact_answer` (target unchanged), в oracle зафиксирован boxed pattern для будущего extraction-измерителя; `fresh_replay: true`, promotion diagnostic, бюджет 150k.

Baseline отправлен без адаптера: **trial_id `521f04975657b76f80259f6d`**, bundle `8bb6795e…`, wait_seconds 0.

**Зачем:** устраняет перекос прежних пакетов (57 из 80 провалов приходили с word_sorting/web_of_lies) и даёт корректную baseline-уверенность на независимых семействах; это подготовка для содержательного boost-класса (87% провалов), а не promotion-доказательство.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))