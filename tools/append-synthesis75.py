from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 75: Astra edit на Qwen3.5-0.8B — +40 pp через убирание петли (2026-12-13)

Источник: Takehi, Teoh, Zhang, Khattab «Sparks of Weight-Space Programming» (MIT CSAIL, Nov 2026) + разбор liqq010.github.io; модель Qwen3.5-0.8B (hidden 1024, FFN 3584); edited weights на HF `RikiyaT/Qwen3.5-0.8B-weight-space-programming`; логи github.com/RikiyaT/lm_understand-logs (`exp8_math/runs/p50c/`).

**Результаты (thinking on, до 32768 токенов):** MATH-500 **7.9% → 48.1%**, GSM8K **13.8% → 67.1%**, IFEval **21.0% → 62.3%**, hit token limit **93.0% → 33.1%**. Замороженная подтверждение на 1152 новых practice problems: **10.6% → 60.4%** (579 rescued, 5 worse). Correct answers всё ещё длинные (median ~9200 токенов) → это не «сокращение thinking».

**Метод (полный рецепт):**
1. **Диагностика:** 96 practice problems (32 GSM8K + 64 MATH train), 1 forward pass; 11 correct, **85 truncated**, хвосты ~95% contain repeated 8-grams → диагноз «петля, не неспособность».
2. **Контрастные пары:** 4 пары, написанные **агентом** (productive vs repetitive, одинаковый prompt и правильный opening) — контраст «продвигается vs застряло», а не «правильно vs неправильно».
3. **Attribution:** per-layer MLP part = `(W_ℓ Δā_ℓ)ᵀ u_ℓ`; слои **15 (0.263)** и **19 (0.250)** — два крупнейших (третий 21: 0.164); контрастная норма растёт 0.16 → 2.6 по глубине.
4. **Edit:** `W' = W − α u (s ⊙ (uᵀW))` на down_proj слоёв 15 и 19, top-**64** нейронов на слой по score `c_j·Δā_j` (~50%/56% положительного score), **α=6** (не аблация, а reversal с усилением); 131 072 весов = **0.016%** модели; относительное Frobenius 10.6%/8.1%.
5. **Controls:** norm-matched random direction (⊥u, тот же ‖ΔW‖_F within 0.03%) → **+1.6 pp ± 3.5 = нет эффекта**; single-layer isolation подтверждает вклад обоих слоёв; teacher-forcing проверка: repetitive continuations становятся менее вероятными, productive почти не меняются, premature close `</think>` оста negligible; copying heads (L15H7, L19H5) halved — менее селективно, отброшено.
6. **Бюджет:** 50 forward passes; с 10–25 passes gains заметно меньше.
7. **Граница:** на Gemma 3 270M (редко петляет) edit не даёт прироста → «убрать препятствие, а не добавить способность».

**Почему это прямо наш класс:** наши детерминированные неверные сетки и повторные петли — тот же failure mode; literature показывает +40 pp при его устранении weight-правкой без обучения. Требуется доступ к `mlp.down_proj` (наши editable tensors — только `attn_output`/`ssm_out`), т.е. расширение каталога движка.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))