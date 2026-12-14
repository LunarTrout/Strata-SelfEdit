from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 15: точный рецепт compression-steering (ASC) и его перенос на наш бюджет (2026-12-13)

Источник: Azizi et al. «Activation Steering for CoT Compression» (2507.04742), таблицы и гиперпараметры.

**Числа:** 50 paired verbose/concise примеров; γ по closed-form KL-constrained scaling ≈ эмпирическому breakpoint; **γ=0.275 на layer 21** (DeepSeek-Distill-Qwen-7B), γ=0.46 на layer 21 (Llama-8B), γ=0.50 на layer 57 (QwQ-32B); слои выбирают mid-layer (early — representations underdeveloped, late — diminished transformation capacity). Эффект: −61.2% (MATH500) и −67.4% (GSM8K) длины CoT при точности без потери (+0.2%/+0.4%), **2.73× speedup**; cross-dataset вектор работает (cosine 0.92 между dataset-векторами → verbosity — shared direction); γ-свип показывает breakpoint: малые γ дают сжатие почти бесплатно, большие рушат точность.

**Перенос на нас:**
1. Наша цель «равная точность при меньшем бюджете» — это ровно compression-класс; он **измерим** отдельно от defect-fixing и не конфликтует с retention.
2.Recipe: собрать 50 пар (verbose/concise) из существющих trials-выводов (не синтетика — реальные прогоны), direction = DiM по layer 21-аналогу (наши mid-late QSA слои ~23–31), γ из KL-ограничения (у нас эквивалент ρ ≈ 0.1–0.3).
3. Метрики: длина + точность одновременно; speedup как side-report; cross-dataset проверка как тест переноса (у нас — transfer_queue).
4. Это **единственный** класс эффекта, который в литературе даёт подтверждённые большие выигрыши при нулевой потере способности → приоритет перед defect-fixing на GDN-слоях.

**Ограничение:** у нас нет доступа к скрытым состояниям вне captured слоёв и нет vLLM-side injection; применяем через factored slots на QSA-слоях, γ в ρ-единицах.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))