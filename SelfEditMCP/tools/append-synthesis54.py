from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 54: формула noise floor и почему наши 1–2 пары дают случайные направления (2026-12-13)

Источник: «Cosine Similarity Is Not Evidence» (2609.30275), код github.com/pvarshh/quantinterp.

**Формула:** `E[cos(r̂_a, r̂_b)] ≈ 1/(1+4/κ)`, `κ = nρ²/d`, где ρ = ‖μ_p−μ_n‖/σ (class separation в единицах шума), n —samples на класс, d — размерность. Валидирована симуляцией на κ∈[0.77,627] с max abs error 0.0015. На Qwen2.5-1.5B-Instruct **ρ = 33–61** по глубине → два независимых прогона estimator'а сходятся на 0.978–0.994 «только из-за выборки»; поэтому опубликованный cosine 0.996 между FP и quantized refusal direction **не** читается как preservation. При INT4 направление **rotate'нулось сверх собственного шума**; при INT8 движение не детектировано (не equivalence claim). Вердикт-правило: `cos < own null − 2·sd` — консервативное, знаковое.

**Translation vs attenuation:** AUROC ровно blind к translation (Δ=0.000) при падении fixed-threshold accuracy 0.735→0.550; attenuation виден (до 0.13); refit threshold восстанавливает 91% при translation и лишь 17–37% при attenuation → «просто recalibrate» работает для одного режима.

**Применение к нам:** при n=1–2 парах и d=2048, ρ~10–60 → κ = nρ²/d ≈ 0.05–3.5 → **floor 0.22–0.86**, т.е. наши DiM-направления согласуются между прогонами на уровне шума; любые cosine/gain-сравнения не были evidence. Отсюда два следствия: (a) нужно n ≥ 50 пар (ToA-Steer plateau) чтобы поднять κ и сузить floor; (b) отчёты обязаны печатать κ и floor рядом с косинусом.

**Действие:** вычисжать κ для каждого direction fit'а; требовать, чтобы наблюдаемое согласие между двумя половинами пар превышало floor; при малом κ не делать выводов о переносе.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))