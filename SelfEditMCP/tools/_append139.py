import io

NL = chr(10)
lines = [
    '- Три набора quick_eval одного `728a5e09…` (off, 6 кейсов) не совпали: 0/0/3/3 (53.5 s), 0/1/2/3 (65.8 s), 0/2/1/2 с early_stop_losses и verdict reject (51.7 s) ⇒ вердикт-метрика не различает правки; любые одно-прогонные conclusions отзываются.',
    '- Практическое следствие: отсев по вердиктам требует либо непрерывной метрики выше измеренного шума (per-site l2, ratio-consistency), либо counted-триалов с ABBA-подтверждением; быстрые прогоны годятся только как генератор гипотез.',
]
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    for line in lines:
        f.write(NL + line)
print('ok')