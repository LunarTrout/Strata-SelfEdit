from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 60: фактическое состояние измерительного пути (2026-12-13)

`engine_info`: applied **off** (bare), engine_layer 23, width 2048, lease_active false, QSA слоты **{3,7,11,15,19,23,27,31,35,39}** ранга 4, остальные 30 — gdn; health ok, max_context 524288. `answer_margin` с 20 реальными токенами (`trials/projection/009e269d…/prompt.tokens`) вернул letter_logits A=12.994, B=10.183, C=10.768, D=10.331 → **margin 2.2257**, ranking A>C>D>B, артефакт `trials/projection/119409f7…/output/margin.logits`.

**Что это подтверждает:**
1. Logit-only измерение **работает** и дёшево (один prefill) → E5-кривая и paired margin доступны через этот инструмент на MCQ-форматных кейсах.
2. Content-правки ограничены 10 QSA слотами; GDN-слоты для content-класса закрыты каузально (LinearQuery +0.021).
3. scan_layers недоступен (0-byte логи, третий повтор) → per-layer shift замеры невозможны без перезапуска lease; фиксируем как инструментарный блокер, не как отсутствие эффекта.

**Следующий конкретный шаг:** собрать 50 контрастных пар на bench-промптах (dense/sparse переписывание собственных трейсов), измерить paired margins и cost-per-correct до любой weight-правки; кандидат — QSA слот 27 с magnitude grid и sign-flip контролем.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))