from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 14: reasoning-дирекции реальны и каузальны; экономия — это отдельная цель (2026-12-13)

Источники: COMPASS (2610.07469) + `amildravid4292/reason-math-correctness`; Azizi et al. ASC (2507.04742); LaTense; Snell et al. test-time compute (2408.03314); Wang et al. plateau (2505.20522).

1. **Reasoning-направление каузально сильно.** На MATH-500 (Qwen3-4B-Base): backward steering роняет 62% → 5% pass@1 (**12× collapse**), ablation почти annihilates accuracy; direction строится из сигнала «correctness собственных попыток ответа», без predefined CoT-характеристики. Значит класс « Steering по reasoning» существует и работает, но требует **сильного донора** (наши rank-1 на GDN его не дают) и KL-matched сравнений (`All steering comparisons are KL-matched` — стандарт в этом репозитории).
2. **Экономия токенов — целевой эффект, а не побочный.** ASC даёт −61.2% длины CoT и −67.4% на GSM8K **без потери точности** (+0.2%). Наши token-savings наблюдения были retracted как cap-артефакты; правильная форма — dedicated compression direction с замером длины и точности одновременно, не «случайная» экономия.
3. **Ceiling:** gains от test-time compute ограничены весами (Reasoning Floor); plateau подтверждён → «приблизить к фронтиру» steering'ом невозможно без изменения весов/способностей.
4. **LaTense** — измерение пределов геометрического steering на StrategyQA/MATH-500/TriviaQA с полными прогонами (partial excluded) → наш протокол должен исключать partial runs, что мы и делаем.

**Итог:** если нужен реальный прирост, цель — compression/reasoning direction на late attention слоях с KL-matched сравнением; если цель — устранение дефекта, то pathway из секции 15 (replay-flip + null-space).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))