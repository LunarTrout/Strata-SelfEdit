from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 56: boost без обучения — три независимых пути (2026-12-13)

Источники: Karan & Du «Reasoning with Sampling: Your Base Model is Smarter Than You Think» (2510.14901); Zhang et al. «Logit Arithmetic Elicits Long Reasoning Capabilities Without Training» (ThinkLogit, 2026.findings-acl.1249); «Reflection Steering» (2608.25542); FaithSteer-BENCH (2603.18329); Goyal & Daumé III specificity/robustness (2026.eacl-long.268); CoT meta-analysis (ICLR 2025).

**Три пути и их границы:**
1. **Sampling-ветка:** RL post-training сужает распределение; base model «умнее», чем показывает greedy → sampling с правильным режимом возвращает способность (согласуется с LED/exploration collapse, часть 43). Our контракт поддерживает sampling → измеримо бесплатно.
2. **Logit-арифметика:** перенос long-reasoning поведения от меньшей модели через logit arithmetic **без градиентов** → аналог для нас: использовать наш собственный редактор/другой прогон как donor логитов, а не weights.
3. **Reflection/disentanglement:** reflection Steering отделяет reflection от reasoning в activation space → токен-efficient inference без entanglement с длиной (наш класс «переписал правильный ответ»).

**Границы:** specificity/robustness — interventions часто меняют смежные.behaviors; FaithSteer-BENCH показывает deployment-aligned провалы; CoT meta-analysis: выгода в основном на math/logic →我们的 ARC-класс частично вне зоны-CoT-выгоды.

**Итог:** boost-план теперь имеет три независимых non-training ветки (sampling, logit arithmetic, reflection steering) плюс weight-direction ветку; каждая должна измеряться в iso-effect рамке с E5-кривой и sign-flip контролем.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))