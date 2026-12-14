import io

NL = chr(10)
body = ('Два прогона нулевой правки (`7bfc535f…`) дали идентичный агрегат 0 wins / 2 losses / 1 tie / 2 BF (49.4 s и 46.0 s) при разных ответах '
        '(ws0 fail 58 и 290 токенов) иwol0-candidate всегда ровно **500** токенов ⇒ потери не attributable правке, а частично артефакт длины candidate-ноги. '
        'Практическое правило: до любого вывода о harm/win нужны повторности null-edit и counted-ноги со свежим base; одиночные quick_eval-вердикты — только гипотезы.')
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(NL + NL + '## Урок 152. Null-edit повторяет 2 loss дважды; wol0 упирается в кап 500' + NL + body + NL)

with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write(NL + '- Контроль шума обязан включать нулевую правку (`7bfc535f…`): она даёт те же 2 losses, что fitted/sign-flip/random/L3 ⇒ вердикт quick_eval не evidence.\n')
print('ok')