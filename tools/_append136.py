import io

NL = chr(10)
body = ('Один и тот же 728a5e09 (bbeh-hard, off, 6 кейсов): job 584a2a65 — wins 0 / losses 0 / ties 3 / BF 3 (53.5 s); '
        'job e2e7af10 — wins 0 / losses 1 / ties 2 / BF 3 (65.8 s). word_sorting-0 меняет tie (200) -> loss (69, «Final answer: 3»). '
        '=> шум инструмента >= одного вердикта; нужны >=2 совпадающих набора.')
add = NL + NL + '## Урок 128. quick_eval шумит на одном вердикте между идентичными прогонами' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')