import io

NL = chr(10)
body = ('answer-produced-rate.py по job-строкам: 096ad1ec — 17 rows, base_rate 0.529 -> cand_rate 0.765 (+0.236, единственный рост); '
        'dddb1ea0 23 rows 0.739->0.696; 1121f762 56 rows 0.589->0.554; остальные равны или ниже. Критерий измерим до генерации.')
add = NL + NL + '## Урок 120. Доля произведённого ответа — новый пред-прогонный критерий' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')