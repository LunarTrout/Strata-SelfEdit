from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Принципы weight-space программирования адаптеров (ресёрч 2026-12-13)

Источники: Rosić "Weight-Space Programming of LoRA Adapters" (zenodo 24816051); Dherin/Munn/Goldwaser "Transmuting prompts into weights" (arXiv 2510.08734); Fierro & Roger "Steering Language Models with Weight Arithmetic" (ICLR 2026); Tan et al. "Analysing the Generalisation and Reliability of Steering Vectors" (NeurIPS 2024); Hao et al. "Patterns and Mechanisms of Contrastive Activation Engineering" (arXiv 2505.03189); Yuan & Vlachos "Evaluating the Semantic Specificity of Representation Steering" (ACL Findings 2026).

1. **Форма optimum-fit.** Оптимальная матричная правка = `(Σ W δᵢ aᵢᵀ)(Σ aᵢ aᵢᵀ)⁻¹` с ridge; усреднение контрастных активаций — это least-squares приближение того же объекта. Значит направление должно строиться из батча примеров, а не одной пары, и величина правки — это η-шкала, зависящая от нормы слоя и размера модели, а не «универсальная семантика».
2. **Контраст в весах, а не в активациях.** `τ+ − τ−` убирает тему, стиль и длину и оставляет поведение; weight-steering обобщается OOD дальше activation-steering при том же узком наборе данных. Наши правки строятся из активационных контрастов на одном сайте — это более узкая форма.
3. **Правки-читалки, а не старты.** Написанные веса работают как readout/switch поверх признаков: один rank-1 switch сохраняет базовые навыки; большой написанный старт вредит; правка после того, как модель уже.fitнулась, ничего не даёт. Это объясняет наши flat/harm при смене формы (rank 2, ridge) и почему композиты не аддитивны.
4. **Защита прежнего поведения нужна явно.** Нуль-целевой terme на текстах базовой модели (как в AlphaEdit) снижает collateral damage: без него правка поднимает KL и портит общие тексты. В наших прогонах мы никогда не меряли KL/энтропию на нетронутых промптах — только вердикты.
5. **Протокол оценки.** Win-правило записывается до теста и требует ≥2 paired SE на тех же строках; половина данных на построение, половина на оценку; слой выбирается по валидации, а не по вердикту теста. Наши ~100 попыток нарушали третий пункт: слой выбирался сеткой и судился вердиктом цели.
6. **Мощность выборки.** Прирост saturates около 80 примеров на направление; при 1–2 парах шум больше эффекта, поэтому одиночные wins (наши win×2 из четырёх смесей) нельзя читать как механизм.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))