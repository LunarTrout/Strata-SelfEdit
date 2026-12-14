import io

NL = chr(10)
add = (NL + NL + '## Урок 68. Отзыв части «вреда»: сдвиг принадлежит бюджету, не правке' + NL +
       'При идентичном suite bbeh-hard-mt (max_tokens 4096): base без адаптера «3» ok false (119 токенов), blk.13-only d441feed8c22d751629b788b (0.05) — «3» ok false (99 токенов, 2.3 s). ' +
       '=> сдвига относительно base нет; раньше приписанные правкам потери «2»→«3» возникают при бюджете 700 и belong к бюджету кейса. ' +
       'Следствие: все прежние сравнения base/candidate должны быть пересмотрены при согласованном бюджете.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')