import io

NL = chr(10)
body = ('Устойчивый локальный критерий найден: `answer_margin` на идентичном входе (ws0-comma.tokens, engine_pid 16948) повторён дважды — margin '
        '**0.4354** и **0.4428** (разность 0.0074), ranking [A,B,C] стабилен, max отклонение letter-logits 0.2119 ⇒ ~1.7% воспроизводимость, против шума '
        'quick_eval-вердиктов (три набора 0/0/3/3, 0/1/2/3, 0/2/1/2) и off-дрейфа 0.4609–2.5938. Ограничение: у инструмента нет параметра адаптера, '
        'значит чувствительность правок требует `set_editor_adapter` (~1.5 мин префилла). Грабль: нужен абсолютный путь к tokens-файлу.')
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(NL + NL + '## Урок 148. answer_margin воспроизводим на ~1.7%' + NL + body + NL)

with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write(NL + '- Локальный критерий с измеренной воспроизводимостью: `answer_margin` (0.4354 / 0.4428, разность 0.0074); требует absolute tokens path и адаптер через `set_editor_adapter`.\n')
print('ok')