from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 48: анти-универсальность depth-правила и выбор числа сайтов (2026-12-13)

Источники: «Inverse Scaling in Activation Steering» (sohailmo.ai): оптимальная глубина **смещается shallower с ростом модели** — Qwen 3B: 70% depth = L25 даёт 70%; Qwen 7B: L19 даёт 17%; Qwen 14B: L33 даёт 0%; «Read-Best Is Not Steer-Best» (2609.22135): probe-best ≠ steer-best, injection layer по probing accuracy — rarely tested assumption; LAP (2604.15557) three regimes и пример Gemma-2-2B regime 2 (A_mlp>0.7 при A_lin=0); steering-block-selection tips: **too few sites → downstream norm/attention denoise (looks like no effect), too many → off-distribution collapse**; Tan et al. (2407.12404): substantial ID/OOD limitations; CogSteer selective layer intervention; Linear Representation Transferability (2506.00653): похожая relative depth для переноса между моделями.

**Ограничение для нашего правила 0.71·L:** оно валидно **для той модели и задачи**, где измерено; для нашей 35B MoE GDN-гибрид нужен собственный logit-lens профиль (|logit(target)−logit(alt)| по слоям) как первый шаг, а не наследование 26/40. Практически: снять логиты на нескольких позициях дефекта → найти пик → выбрать ближайший QSA слот (23/27/31).

**Число сайтов:** один глубокий сайт может выглядеть как «no effect» из-за denoise; много — collapse. Значит наш K∈{2..5} routed-кандидат лучше одиночного; и наши прежние одиночные правки на GDN = ровно «too few» режим.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))