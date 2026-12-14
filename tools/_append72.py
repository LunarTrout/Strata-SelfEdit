import io

NL = chr(10)
add = (NL + NL + '## Урок 72. Контроль harm до запуска: адаптер блокируется preflight' + NL +
       'Попытка отправить blk.13.ssm_out 0.05 (d441feed8c22d751629b788b) на четыре независимых кейса вернула status **invalid**, stage research_preflight, error "This intervention already caused harm. Change mechanism, not dose." и cases [] / summary null (0 токенов). ' +
       '=> гейт控制器 knows the adapter history; повторная доза запрещена системно, значит следующий шаг обязан менять механизм (другой слот/операция/источник направления), а не величину.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')