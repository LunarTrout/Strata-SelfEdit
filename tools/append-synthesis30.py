from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 30: почему правка не закрывает ошибку — три конкретных механизма (2026-12-13)

Источники: Ameisen et al. (2604.15557) LAP-три режима; Braun «Understanding Unreliability of Steering Vectors» (2602.17881); Nelwan & Wicaksono per-instance multi-layer steering (2608.08829); Carroll «Steering the Prior»; agent-loop-skills `loops/blue-team/tools/verify.py`; Marquart fix-effectiveness statistics.

1. **Prior override на конкретном слое.** Пример GPT-2 Small: при worked examples правильный ответ (New Delhi) лидирует в residual stream до слоя 8, затем на слое 9 его перезаписывает частотный приор (Mumbai). Вывод: если наша ошибка — перекрытие prior'а, **steering direction не поможет**; нужен locate на слое overwrite и правка там (наши ранние слои как раз это и делают).
2. **Severe oversteer конфигурации.** 942 severe oversteer events, **97% в одной конфигурации** (Desire-to-create-allies на Llama при uniform schedule), с ростом по K (30/261/624 при K=3/4/5) и медианной инфляцией 810 perplexity points → overdose локализован в schedule, а не «в середине». Наш α-свип по слоям — тот же класс ошибки: мы не контролируем schedule, поэтому получаем редкие выбросы вместо системы.
3. **Crystallization gap** подтверждён как причина DiM-провала: концепт present, но не output-aligned; нужны nonlinear amplification methods, а не DiM.
4. **Closed-loop verification:** fixer должен считать, сколько классов каталога закрыта и что ничего не сломано; requires **bound proof** (completed verification run, eval gate), симуляция — не доказательство. Marquart: статистика fix-effectiveness для eliminated mechanisms должна учитывать риск «тест прошёл, Though механизм жив».

**Наш вывод:** наши 0 принятых переносов — ожидаемый результат при (a) не-tom механизме (prior override), (b) отсутствии schedule-контроля, (c) DiM на не-output-aligned концептах. Правка должна выбираться по механизму ошибки, а не по слою-по-вердикту.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))