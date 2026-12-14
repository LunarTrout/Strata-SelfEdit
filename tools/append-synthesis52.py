from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 52: сводный контракт boost-адаптера для нашей модели (2026-12-13)

Объединяет части 26–51 в один исполняемый контракт.

**Объект правки:** `blk.{23|27|31}.attn_output.weight` (QSA слоты), никогда `ssm_out` для content-класса (LinearQuery: state recovery +0.021).
**Слой:** по собственному logit-lens профилю (relative depth ~0.71 → ~28); проверить на 22/26/30-аналоге, как ToA-Steer делает per-sample oracle сравнение.
**Direction:** DiM/PCA-первый компонент из **N=50** контрастных пар (dense/sparse или ACT/THINK аналог), 100 forward passes, без градиентов.
**Доза:** фиксированный reference norm r; magnitude grid с выбором по **held-out accuracy** на probe-кластерах (PCA+K-means, K∈{2..5}); знак per-cluster; guard ρ/KL против off-manifold.
**Контроль:** size-matched random + random-direction + permutation + label-shuffled кластеры; Δrel с control tokens; распределение контролей (не одна реализация).
**Измерение:** paired margin difference + cost-per-correct как primary (наш baseline 16 431 токенов/pass), MDE заявлен; вердикт-trial только для fail→pass на both_failed инвентаре (134 cells, топ `transition-a`).
**Baseline'ы, которые обязан beating'аться:** prompt-level budget hint, sampling diversity+verifier (ARC: 53→69.5%), static steering ±m, LED-подобный temperature sweep.
**Retention:** отдельная нога на нетронутых кейсах; preserve-спецификация в журнале (MIR-1).

**Ожидаемый размер эффекта по literature:** +2…12 pp accuracy в агентском/decision классе при routing-preserving правке; −40…65% токенов для compression-класса; +0.6…1.0 pp pass@n для exploration-класса. Если кандидат не достигает этого на measurable метриках — класс закрывается, а не переобъявляется.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))