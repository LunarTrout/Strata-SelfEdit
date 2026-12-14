from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 88: answer-cue baseline отправлен (2026-12-13)

Манифест `trials/manifests/answer-cue-baseline.json` (`tools/make-answer-cue-manifest.py`): те же три кейса, но prompt дополнен объявленным cue «After the reasoning, write the final answer inside \\boxed{} on its own line.»; grader unchanged (`exact_answer`, target из bench), `fresh_replay: true`, promotion diagnostic. Baseline отправлен без адаптера: **trial_id `63064c36280fe791f768cf70`**, bundle `3a669586…`, wait_seconds 0.

**Зачем:** измерить, сколько из 71 «no_answer» ног на самом деле извлекаемы при явном cue — это separates out измерительный шум от содержательного провала и даёт baseline, который обязан beating'аться любым адаптером (AOT: +7–9 pp у малых thinking models).

**Правило:** результат используется как объявленный измеритель; оракул/target не менялся, promotion по-прежнему требует absence of proof и retention-ноги.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))