from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 35: VerifySteer blueprint под наш класс ошибок (2026-12-13)

Источник: «The Hidden Signal of Verifier Strictness» (2605.20745), Qwen3-8B/Qwen3-1.7B/FARE-20B на ProcessBench и Hard2Verify.

**Blueprint (прямой перенос):**
1. **Direction:** `d_strict = mean(h_TR) − mean(h_FA)`, где h — скрытое состояние **delimiter token (`\\n\\n`)** перед verification paragraph'ом; `d_lenient = mean(TA) − mean(FR)`. Тренировочные наборы: 1000 problems × 16 rollouts, отдельные 1000 для валидации.
2. **Форма инъекции:** `h' = ‖h‖·(h+αd)/‖h+αd‖` — **renormalization preserving ℓ2 norm**; α ∈ {1.0…3.0}. Это та же нормосохраняющая форма, что FR (`h/(1+α)`), и она снимает нашу проблему «доза зависит от нормы слоя».
3. **Эффекты:** `d_strict` −**33.3%** under-critical (false accept) ошибок; `d_lenient` −**56.5%** over-critical (false reject); TNR/TPR улучшаются; fluency сохраняется; эффект **локализован вокруг layer 22** из 36 → для нашей 40-слойной модели аналог ~24, т.е. наши QSA слоты **23 и 27**.
4. **Выбор слоёв:** linear separability AUC (classifier TR vs FA) по слоям → top-6 shortlist → 2 финальных по раннему steering-эффекту на минимальном subset (GSM8K). Probe для routing — трёхслойный MLP, слой по validation AUC (23 для Qwen3-8B, 17 для 1.7B).
5. **Гейты:** sample-level routing по probe score с порогами τl/τh; delimiter-level gate `g_k = 1[cossim(h_k, d_sel) < ρ]` (ρ 0.4–0.7) → правим только misaligned токены.

**Почему это наш класс:** наши детерминированные ошибки — «переписал правильный ответ» = over-critical/false-rejection → нужен `d_lenient`-тип направления на delimiterslayer 23/27 с renormalized формой и cossim-gate. У нас есть cos/gain через `route_select` и margin через `answer_margin`;缺少 только delimiter-position captures — их можно снять на реальных промптах bench-кейсов.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))