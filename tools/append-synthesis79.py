from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 79: риск false negatives в наших грейдерах — внешний стандарт (2026-12-13)

Источники: Ganapaneni (Medium, 2026-02-17): «over half my model's correct answers were scored as wrong»; Ye et al. (2607.10240): human-validated semantic judge (97.6% precision) audited **37k+ official errors** across 6 VQA benchmarks и показал evaluator-dependent instability; `mrhimanshu/inspect-scorer-audit`: labelled benchmark for scorer disagreements with Inspect AI open issues; Jouve & Sharma (zenodo 22363762): coverage-optimal answer keys и limits of normalization; Ghotra (zenodo 24409116): mutation analysis of extraction scorers — «do LLM pipeline evaluations notice broken preprocessing?».

**Наш статус:** у нас уже есть `tools/audit-parser-offline.py`, `repro-lean4-grader.py`, `repro-chem-grader.py`, `normalize-answer-grader.py` — т.е. практика аудита присутствует. Но **нет измеренной доли false negatives** на наших прогонах; без неё «clean failures» (606 ног) остаются неклассифицированными между «модель не решила» и «грейдер не принял форму».

**Правило:** любой boost-кандидат оценивается только после объявления diagnostic-ноги «strict vs relaxed extraction»; если расхождение велико, вердикт-trial интерпретируется как INCONCLUSIVE по содержательной части. Это не смена оракула, а дополнительный объявленный измеритель.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))