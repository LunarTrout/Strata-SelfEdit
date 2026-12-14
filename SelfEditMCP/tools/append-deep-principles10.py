from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Глубокий ресёрч, часть 10: путь к фронтиру — дописывать алгоритмы, а не сдвигать поведение (2026-12-13)

Источники: Rivadeneira Quintero et al. «Don't Train It, Write It» (2611.28483); Huang et al. «Grafting a Machine-Checked Adder and Multiplier into Qwen3.5-0.8B/-4B» (zenodo 24423783); Sah «A CPU Inside an LLM» (2611.26450); algoretico/carry-edit; Zhou et al. «Hidden Signal of Verifier Strictness» (2605.20745); RouteVerify (2611.25780); uncertainty heads (2511.06209).

1. **Способности можно записать, а не натренировать.** На Qwen3.5-0.8B (наш гибрид!) дописанные gated attention heads + MLP neurons дают умножение, точное до 20 цифр, при обучении на 6-значных числах; тот же бюджет LoRA этого не делает. Значит «приблизить к фронтиру» = **компилировать недостающий алгоритм в веса**, а не искать вектор поведения.
2. **Exact-circuit primitives с контролем дрейфа нормализации.** Sah: closed-formgrafting с ограничением per-layer normalization drift и сохранением NL-компетенции; carry-edit ищет конкретный механизм (цепля переносов) и правит его точечно. Наш класс ошибок на ARC — перенос значений и упаковка, это точно такой «механизм», а не абстрактное поведение.
3. **Verifier-строгость управляется latent-правка.** 2605.20745: существует verification-specific hidden-сигнал; selective latent steering меняет строгость верификатора → можно повышать качество step-wise проверок без RL. Это реалистичный путь «замкнуть ошибки проверки» вместо общего steering.
4. **MoE router для шагов не годится как верификатор.** RouteVerify: замена router logits сдвигает суждение, но logits правильного и ошибочного шага **редко** сдвигают один и тот же вход по-разному → dissociation; то есть роутер читает «какой шаг», а не «верен ли».
5. **Uncertainty heads дешевле PRM.** 2511.06209: UQ-head'ы верифицируют шаги без process-reward модели; применимо как бесплатный гейт перед записью правки.

**Следствие для нашей цели:** ранг-1 steering по поведению — не тот инструмент для «приблизить к фронтиру». Реалистичный маршрут: (a) измерить дефект-класс на нетронутых кейсах (перенос/упаковка/обрыв); (b) скомпилировать точный модуль-правка в late full-attention колонки с нуль-пространственной защитой; (c) гейт по verifier/UQ-сигналу; (d) проверка против size-matched random controls и KL; (e) retention на прежних навыках. Каждый шаг проверяем до полного прогона.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))