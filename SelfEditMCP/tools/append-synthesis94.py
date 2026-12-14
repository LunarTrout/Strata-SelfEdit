from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 94: обновлённый контракт после измерений окна (2026-12-13)

**Что изменилось по данным:**
1. Форматный класс закрыт **без весов**: prompt cue → `\boxed{}` с правильным ответом во всех трёх diagnostic-кейсах; смещение вердиктов от извлечения = 13% non-pass ног; budget walls редки (11/9/3).
2. Значит **87% провалов — содержательные**, и это единственная цель для weight-кандидатов; наши прежние свипы меряли на смешанном сигнале (формат + содержимое) → отсюда немонотонность и «wins» без доказательств.
3. Инструментальная база: dual/triple grader манифесты (`relaxed-extraction-diagnostic`, `answer-cue-baseline`, `cue-extraction-diagnostic`), movability через `answer_margin`, cost-per-correct baseline 16 431 токенов/pass, MDE ≈279 токенов, κ-floor требует n≥50 пар.

**Контракт-итог:** кандидат = содержательный direction на QSA слоте 23/27/31 (LDA/AffineGaussian, ρ/KL guard, sign-flip, распределение контролей) + **обязательная** extraction-нога в каждом пакете + retention; форматный класс measuring'ится prompt cue и не даёт promotion.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))