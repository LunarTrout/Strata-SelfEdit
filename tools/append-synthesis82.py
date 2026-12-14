from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 82: diagnostic baseline снят на кейсах с высоким риском extraction (2026-12-13)

Манифест `trials/manifests/relaxed-extraction-diagnostic.json` (создан `tools/make-relaxed-diagnostic-manifest.py`): три кейса из strict-аудита — `web_of_lies-0`, `word_sorting-1`, `boardgame_qa-0`; driver `pi_prompt`, `fresh_replay: true`, `held_out: false`, grader `exact_answer` с `oracle.answer` из bench target; promotion = diagnostic; reasoning_effort max.

Отправлен baseline **без адаптера**: `trial_id c6ef6cdb2d4dea5115a3e0d8`, bundle_sha `44921a4f…`, status queued, wait_seconds 0 (по правилам не ждём внутри вызова).

**Зачем:** этот прогон даёт baseline-уверенность на кейсах, где 33 из 58 строгих non-pass ног содержали gold → если при relaxed-чтении часть проходит, значит наши прежние вердикты занижали и baseline, и кандидатов; это объявленный diagnostic, а не смена оракула.

**Правило интерпретации:** результат используется только для калибровки measurement noise; promotion по-прежнему требует absence of proof и retention-ноги.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))