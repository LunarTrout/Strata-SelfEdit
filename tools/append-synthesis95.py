from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 95: First-Order Steering — теоретическая связь weight-правок и steering (2026-12-13)

Источник: Kunda, Kurz, Dominik, Maoz «First-Order Steering» (2610.04283).

**Метод:** activation steering как **первый порядок** weight update, параметризованного вектором s: якобиан каждой скрытой слоя по s даёт колонки = directions в activation space, которые **композируются сложением**; **Hessian norm** каждого компонент даёт theoretical bound на ошибку аппроксимации (то, чего не было у CAA/RepE/SAE/AcT); HeRD-Merging минимизирует эти error terms (residuals r1 KL, r2 mixed Jacobian ratio, r3 covariance ratio, r4 correction magnitude; Levenberg-Marquardt для η), сохраняя conventional merging performance.

**Почему важно для нас:** наш адаптер — weight-правка (factored slots), а измерение — behavioral; first-order steering даёт мост: **ошибку нашего «steering» можно оценить аналитически** через Hessian/Jacobian norms до прогонов, и объясняет, почему наивные композиты интерферируют (нужен correction term R_S, а не сложение). Практическое следствие: при multi-slot адаптерах использовать ортогонализацию + контроль mixed-Jacobian ratio; при одиночных — считать, что our α действует только в пределах первого порядка.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))