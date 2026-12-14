from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 23: Fractional Reasoning — форма правки и рабочие α (2026-12-13)

Источник: Liu et al. «Fractional Reasoning via Latent Steering Vectors» (2506.15882v2).

1. **Форма.** `h_steer` = первый главный direction набора `{h(X_pos) − h(X_neg)}` (unit norm), применяется как `h̃ = Rescale(h + α h_steer)` с **Rescale(h) = h/(1+α)** → интерполяция `(1−β)h + β h_prompt`, где β = α/(1+α); при β=1 это обычный prompting. Это **нормосохраняющая** правка — наш rank-1 проекционный вид (`y − α u(uᵀy)`) близок по духу, но не сохраняет норму потока; добавление Rescale-формы устраняет «drowning/outweighing» эффекты между слоями.
2. **Рабочие α: [-0.15, 0.15]** (saturates beyond), m (число пар) 128→512 почти не меняется (GSM8K 89.3/89.5/89.6; GPQA 36.9/37.9/37.4) → направление устойчиво к размеру набора, доза мала. Наши α=0.05 от ||y|| по величине сопоставимы, но форма другая.
3. **Выигрыш:** average accuracy Qwen-2.5-7B 58.0 → **61.4** (MATH500 82.6→84.9, GSM8K 32.3→35.4, GPQA 60.6); Llama-3-8B 45.9 → **31.8→…**, а именно 45.9→31.8 неверно: Llama 30.4→**31.8** (GSM8K 78.9→80.1, MATH500 28.3→32.3, GPQA 45.9→48.1). Reflection: 23.6→59.2 baseline prompt→**61.4** FR для Qwen.
4. **Плюс scaling:** FR лучше majority vote и best-of-N при разных бюджетах; α-разнообразие важнее размера набора → our route_select по слотам + малые α в Rescale-форме — прямая реализация.

**Вывод:** попробовать форму `h/(1+α)` (или её projection-аналог) с α ∈ [-0.15, 0.15] на late QSA слотах, с m ≥ 128 парами; это единственный класс с подтверждённым **+3 pp average** без обучения.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))