from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 24: DenseSteer — in-domain anchor и перенос на наш цикл (2026-12-13)

Источник: Lin & Kim «DenseSteer» (2605.29247), код github.com/oyy2000/DenseSteer.

1. **Dense Reasoning:** более точные модели дают **меньше шагов при большей плотности информации на шаг**; это структурная, а не стилевая цель.
2. **Ключевой приём — Dense-Rewriting:** положительный якорь строится из **собственных** трейсов модели, минимально переписанных в dense-форму (у них GPT-5.1 как rewriter), а не из teacher traces старшей модели → низкий NLL и нет distribution shift; InFamilySteer (teacher traces) даёт сопоставимый результат, но хуже по NLL-селекции.
3. **Числа (Qwen-2.5-3B-Instruct):** avg 61.2 (zero-shot CoT) → **62.5** DenseSteer (MATH500 63.0→64.6, AIME 0.0→10.0, AMC 42.5→42.5, OlympiadBench 20.0→20.7), GSM8K 83.6→84.8; Llama-3.2-3B: 52.5 → 52.7 (смешанно). N=50 пар, greedy decoding, λ ∈ [−20,20] по слою на validation-подмножестве GSM8K-train.
4. **Что это даёт нам без обучения:** our редактор может переписать свои verbose-трейсы из существующих trials в dense-форму (in-domain anchor) → собрать 50 контрастных пар `(dense, sparse)` на **одних и тех же** query, извлечь DiM по слоту, λ подобрать по validation-подмножеству bench-кейсов (не test), затем один прогон с retention. Это единственный класс, где literature показывает +1…3 pp avg у малых моделей при низком NLL — и наша модель имеет A3B активных параметров, т.е. близка к их «small model» режиму по способности к multi-step.

**Ограничение:** у нас нет доступа к скрытым состояниям кроме captured слоёв и факторизованных слотов; λ в ρ-единицах, не в [-20,20].
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))