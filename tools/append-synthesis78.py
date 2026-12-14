from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 78: Format Tax —our оракулы платят его молча (2026-12-13)

Источники: D'Antoni «The Format Tax» (2604.03616): требование structured output (JSON/XML/LaTeX/Markdown) **существенно degrade** reasoning и writing на open-weight моделях; constrained decoding объясняет только часть; **доминирующая стоимость входит на уровне prompt** (сами format-instructions); Fan et al. «Capacity, Not Format» (2606.09410): delayed structure (сначала自由 reasoning, потом reformat) даёт recovery 79.5% на Haiku 4.5 (89.0 CoT → 82.0 simultaneous → 79.5% recovery), Sonnet 4.6 91.0 → 94.0 delayed; «Calibration Floor» (2608.04355): format repair может masquerade'ить как self-correction на small-to-mid scale; MAST/AgentDebug/Aegis: таксономии ошибок (format_error, invalid_action, parameter_error, tool_execution_error) и маппинг к earliest unrecoverable component.

**Наш риск:** наши `exact_answer` грейдеры сравнивают весь вывод → **мы измеряем format tax как ошибку reasoning**. Значит часть наших «clean failures» (606 'other' ног) может быть форматной, а не содержательной; это надо разделять (например, извлекать ответ по правилам и мерить отдельно), иначе любой boost-кандидат будет оценён на шумномbaseline.

**Действие:** добавить в контракт diagnostic-ногу: тот же кейс с relaxed extraction vs strict exact_match; если расхождение велико, классифицировать провал как format, не reasoning. Это не смена теста — дополнительный измеритель, объявленный заранее.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))