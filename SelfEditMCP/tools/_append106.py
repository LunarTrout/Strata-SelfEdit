import io

NL = chr(10)
body = ('_stable_filter.py (порог >=3 триалов): единогласных кейсов 22 — 19 tie, 1 both_failed (linguini-0, 4 trials), '
        '2 win (raven 5, river 5). Значит доступны лишь linguini-0 как стабильный base-fail и raven/river как стабильные win.')
add = NL + NL + '## Урок 103. Единогласных кейсов мало: один base-fail и два win' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')