import io

NL = chr(10)
body = ('Недетерминированность off-плеч измерена: тот же prompt (`prompt_sha256` ffa18bcd…, 1658 токенов, engine_pid 16948) в run `6a9ccc37…` дал base '
        'logit_margin **-1.8441064357757568** и sham **-2.3050432205200195** (расхождение 0.4609) при всех плечах `selfedit: off`; run `b6e988e5…` дал '
        'max_abs_delta base↔sham **2.593813** и base↔rollback **1.954552** (changed_values 248320). ⇒ логитный/diagnostic-канал шумит сильнее эффектов '
        'правок и годится только как генератор гипотез; ретракция Урока 144 подтверждена.')
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(NL + NL + '## Урок 147. Off-плечи расходятся на 0.46–2.59 логита' + NL + body + NL)
print('ok')