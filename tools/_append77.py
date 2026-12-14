import io

NL = chr(10)
add = (NL + NL + '## Урок 77. Внутриклассовый контроль обнуляет «большая норма = сигнал»' + NL +
       'Слой 23, CAA-промпты: внутриклассовый pooled (pos против pos) difference_norm 2.282586 и пара 3.254275 больше opposite-class pooled 1.612532 и пар 3.1289/3.14318. ' +
       '=> норма разности сама по себе не является сигналом; обязателен ratio opposite/within (>1) для подтверждения, «pooled<pairs» лишь отсев явно несогласованных классов.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')