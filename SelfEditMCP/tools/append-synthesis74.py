from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 74: d′-фильтрация слоёв — 97% выигрыша за 15 прогонов вместо 110 (2026-12-13)

Источник: Hundia, Agrawal, Goyal, Wiegreffe «Sweep Less, Steer More» (2611.01496); Gemma-2-9B-IT / Llama-3.1-8B / Qwen3.5-9B; 5 behaviors (myopic-reward, corrigibility, hallucination, survival-instinct, sycophancy); слои 10–31 (22), 5 steering factors → полный sweep = 110 runs.

**Числа:**
1. **MCQA:** top-1 по training d′ восстанавливает **median 83%** лучшего gain, top-3 — **97%**, при 5 и 15 steered runs (**−86%/−95%** прогонов); median gap к лучшему слою 0.04 (top-1) и 0.02 (top-3); hallucination — худший случай во всех трёх моделях.
2. **Open-ended:** layer selection переносится — top-3 восстанавливает **90–100%** в зависимости от training-token выбора (mean-pooled / last-token / prompt-only); для prompt-only и mean-pooled пример: myopic-reward Gemma 0.33→0.85/1.00 (best 1.00), hallucination Llama 0.26→0.98/0.98 (0.98).
3. **Per-instance κ предсказывает** success только в high-d′ MCQA-датасетах и **ломается** в open-ended across behaviors/models/training tokens → вывод авторов: результаты single-token MCQA не переносятся на длинную генерацию.
4. **Данные:** 128 train / 32 val / 32 test пар на behavior; пары строятся system-prompt'ами (модель сама производит matching/non-matching), а не редактированием базовой генерации (авторы проверили и отвергли внешний editing).

**Наш план:** считать d′ из training активаций (дешёво, безextra compute) и steerить только top-3 слои; это заменяет наш 100-попыточный свип на ~15 прогонов с сохранением 97% gain. Ограничение: d′ — прокси слоя, не per-instance; для наших agent-кейсов per-instance предсказание невалидно (open-ended ломается).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))