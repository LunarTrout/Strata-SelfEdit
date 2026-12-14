from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 64: предсказание длины из префилла — дешёвый proxy для compression-класса (2026-12-13)

Источники: ALPS (zenodo 19078430): **generation length закодирована в prefill representations** — линейный probe на last-token активации intermediate слоёв предсказывает длину (inference scheduling); Fuel Gauge (2603.10335): CoT «fuel level» r_i из hidden signal с экстраполяцией до zero-crossing; Logit-Gap Steering (2506.24056): forward-pass diagnostic через Δlogit gap, точный расчёт требует два pass'а на кандидат-токен, аппроксимируется; SelfHalt (zenodo 21284022): probe-free intervention на всех heads слоя + аудит steering для length control; HWDance/probe-vs-behaviour: observational vs interventional методы; grasp dose-definition: фиксированный reference norm r и δ(α)=α·r/‖v‖·v.

**Перенос:** наш `answer_margin` — prefill-only инструмент; значит мы можем строить **prefill-прокси** для compression-класса (ожидаемая длина/вероятность остановки) без генераций, а полный trial использовать только для подтверждения. Это снижает цену E5-кривой с 7 полных прогонов до 7 префиллов.

**Ограничение:** прокси валиден только если коррелирует с фактической длиной — надо один раз сверить на ~20 кейсах (prefill proxy против реальной длины из `usage`), иначе он становится новым unreadable-сигналом (см. часть 63).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))