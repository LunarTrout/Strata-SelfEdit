import io

NL = chr(10)
add = (NL + NL + '## Урок 87. Полная per-site таблица шума на идентичном входе' + NL +
       'run dd4ce9aa (tokens 1658, position 1500): sham intervention_l2 L0 0.0, L1 9.206579e-05, L2 0.007275, L3 0.061638, L4 0.033238, L5 0.136728, L6 0.176022, L7 0.419763, L13 0.270507, L23 3.646370, L25 3.655138, L29 5.833350, L31 2.203481; rollback до 22.898 (L29). ' +
       '=> ранние слоты шумят на 2-5 порядков меньше late-слоёв; порог обязан быть per-site, а не глобальным 1.75/3.6.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')