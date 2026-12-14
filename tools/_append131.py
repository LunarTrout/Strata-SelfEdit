import io

NL = chr(10)
body = ('run 6d659d96 (layer 23 router+route, позиция 1500, 1658 токенов): router_effect.l2 3.7921 при drift scale 9.2685, intervention_l2 4.2170, '
        'rollback 4.6343; moe_route donor same_order false с shared_experts 3 против base 8 (rollback тоже 3). '
        'Донор меняет маршрутизацию, но не превосходит rollback-контроль => причинного сигнала нет.')
add = NL + NL + '## Урок 124. MoE-донор меняет экспертов, но не превосходит rollback' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')