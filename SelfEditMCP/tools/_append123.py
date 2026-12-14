import io

NL = chr(10)
lines = [
    '- Пять инстансов output-правки на layer 23 (Frobenius 0.05 / 0.02 / 0.005 / 0.001 и scale −1) дают один паттерн в quick_eval: wins 0, losses 1 (`word_sorting-0`, base passed → candidate failed), ties 1, both_failed 2; время 37.9–41.7 s.',
    '- Доза и знак — не рычаги: ratio candidate/base на loss-кейсе 0.297 / 0.469 / 0.536 при разных нормах; канал закрыт по механизму, а не по дозе.',
    '- Быстрый контур `quick_eval` (4 кейса, ~40 s) + `truncation-guard.py` теперь стандартный пред-прогонный отсев; counted-триалы тратятся только на кандидатов без truncation-flag.',
]
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    for line in lines:
        f.write(NL + line)
print('ok')