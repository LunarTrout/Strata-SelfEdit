import io

NL = chr(10)
lines = [
    '- Быстрый контур `quick_eval` (4 кейса, ~37–40 s) заменяет ручной fastloop: три независимых инстанса (l13 `8c8d7e9c`, l23 0.02 `6bc3123c`, l23 0.005 `1cc72cb3`) дали один паттерн — wins 0 / losses 1 / ties 1 / both_failed 2.',
    '- Механизм вреда измерен: обрыв длины ответа на кейсе, где base проходил (`word_sorting-0` 192→56/57/90, ratio 0.29–0.47) → loss; guard `truncation-guard.py` предсказывает это до counted-триала.',
    '- Новые factored-инстансы возможны только на layer 23: `pack` с l36-gate отклонён («unique supported attention or GDN output tensor»), `build_projection_program` для blk.31 — «not compiled».',
]
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    for line in lines:
        f.write(NL + line)
print('ok')