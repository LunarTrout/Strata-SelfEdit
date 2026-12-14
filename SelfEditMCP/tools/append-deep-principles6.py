from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Глубокий ресёрч, часть 6: поздние слои и точечные колонки (2026-12-13)

Источники: Vicentino «The Lever Is Late» (+extended, decision-locator); ashishshroti14/qwen3.5-wsp (WSP на гибридах Gated-DeltaNet+Full-Attention); QK-Restore «Attention Amnesia in Hybrid LLMs»; Li «Where the Answer Is Born» (quantized hybrid, preregistered interventions); Billa «Predicting Where Steering Vectors Succeed» (LAP); Oozeer «Activation Space Interventions Can Be Transferred Between LLMs»; «Small Vectors, Big Effects»; BRFP (zenodo 22097453).

1. **Глубина решает больше, чем направление.** На Qwen3.6-27B mid-layer (L23) и verdict-фичи дают **null**, а эффект появляется только в последних ~12 слоях (L51–L63): patching late block поднимает P(finish) на +0.13…+0.15 и даёт реальный tool-call в 42% точек (5/12, McNemar p=0.031 против 0/12). Для нашей 40-слойной модели это слои **~34–39**, то есть почти весь наш свип (L3–L23) был в заведомо-null зоне.
2. **WSP на наших гибридах уже существует.** qwen3.5-wsp правит **64 колонки `mlp.down_proj` в 2–3 слоях** = 0.0056–0.0154% параметров, без backprop, лечит петлевые патологии. Вывод: точечные колонки лучше полного ранг-1 сдвига выхода;我们的 factored-слоты надо целить в узкие колонки/головы.
3. **Recall и reasoning разделены.** CoT-SFT поднимает MATH500 (4.7→49.3), но recall коллапсирует; глобальный recall несут единичные оставшиеся full-attention слои. Значит правка «решения» и правка «переноса значений» — разные сайты; нельзя мерить их одним вердиктом.
4. **Предсказатель успеха до прогонов.** LAP (применение unembedding к промежуточным состояниям) предсказывает, где steering сработает, без обучения; single-layer векторы не достигают all-layer. Это дешёвый скрининг вместо trials.
5. **Transfer между моделями возможен, но не для всех слоёв/концептов** (Oozeer: успех падает после ~14 слоя у Qwen/Llama), что согласуется с поздней локализацией и объясняет наши провалы переноса.
6. **Минимальная selective интервенция на границах инструментов** (BRFP, 2380 BFCL задач) — правки в моменты решения о вызове инструмента, а не в любом месте генерации.

**Итог:** следующий кандидат — task-matched donor в **поздних слоях 34–39**, точечные колонки/головы, gate по margin/LAP, placebo-replay нога, и раздельные метрики для «переноса значений» (attention) и «режима ответа» (recurrence).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))