import io

NL = chr(10)
body = ('run 44bae19f (layer 23, позиция 1500, 1658 токенов): router logits base delta_l2 0.0 (elements 256), noop intervention_l2 4.9736, '
        'rollback 4.8122; moe_route base/noop same_order true с shared_experts 8 и changed_weights_l2 0.0, rollback same_order false с 3 shared. '
        '=> self-подмена роутера не меняет маршрутизацию; причинный тест требует донора того же тензора.')
add = NL + NL + '## Урок 122. MoE-канал: self-подмена нейтральна, различим только rollback' + NL + body + NL
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')