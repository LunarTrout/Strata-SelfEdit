from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Глубокий ресёрч, часть 7: прямой аналог нашей модели (2026-12-13)

Источники: ashishshroti14/qwen3.5-wsp (README + 32-cell quantization audit); Takehi et al. «Sparks of Weight-Space Programming» (MIT CSAIL); QK-Restore; Li «Where the Answer Is Born».

1. **Точные числа на гибридах той же размерности.** Правка **64 колонок `mlp.down_proj` в 2–3 full-attention слоях** = 0.0056–0.0154% параметров даёт: MATH-500 67.2→81.6 (+14.4 pp, 1.75× меньше токенов) и 42.4→71.6 (+29.2); AIME24+25 8.3→38.3 (4.6×); GPQA +4.0/+9.6; MMLU-Pro +5.5/+8.8; HumanEval −3.65 на 9B (честно заявлен trade-off). Это **способность, а не только эффективность** — в отличие от MoE-router steering.
2. **Design Law для 4-bit.** Единственный чекпоинт, правивший Gated-DeltaNet слой (L26 у 4B), выиграл на MATH-500, но **проиграл на GSM8K при 4-bit RTN (−12.7 pp)** из-за повторного текста после `</think>`. Правило: при квантованном деплое править **только full-attention слои**. Наш trunk — IQ3_XXS (4-bit класс) → наши победы на GDN-слоях (L5, L13, L37) должны считаться шумом, а не механизмом.
3. **Способ работы.** Contrastive diagnosis → выбор колонок SwiGLU `mlp.down_proj` → conditional surgery; проверка на held-out (GSM8K/MATH-500/IFEval) под официальным сэмплингом + OOD. Наша процедура (blend по выходу слоя) не использует ни колоночную точность, ни conditional gate.
4. **Устойчивость к квантованию правок.** Тонкие правки 0.0056% выживают BF16→NF4/W4A16 и даже «армoriруют» против коллапса базовой модели (2B GSM8K 3.3% → 40.0%). Значит низкая квантовошумовая значимость наших доз — не причина провала; причина в **слое и форме** правки.

**Пересобранный план Generation N+1:** править `mlp.down_proj`-колоночные слоты в **full-attention** слоях (у нас QSA-сайты 3/7/11/…/39) в **поздней зоне 34–39**; donor из replay-flip пары с placebo; gate по margin/LAP; метрики: точность + повторный текст после финала; проверка retention на нетронутых кейсах.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))