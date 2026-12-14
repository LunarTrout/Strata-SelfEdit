from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 59: logit-only ветка — обход отсутствия hidden-state доступа (2026-12-13)

Источники: SWAI «Steering Language Models Before They Speak» (2026.emnlp-main.2159): training-free, injecting precomputed token-level score bias into logits at every decoding step via LogitsProcessor, build score table from labeled corpora; ThinkLogit/MTI/LEASH — logit-only и model-agnostic (в отличие от GALI/ITI/NL-ITI, которым нужны layer/head activations); SDA (2511.16324) distribution alignment без fine-tuning; CoS (context-steering) — два forward pass'а и difference in log-probs как contextual influence, scaled by λ; openlogprobs — reverse-engineering full probability vectors через logit bias; ntrillard/logit-steering — vocab-logit contrast на Qwen2-1.5B, top-200 coordinates as offset.

**Почему это важно для нас:** наш движок не даёт hidden states дёшево (scan_layers пустой), но `answer_margin` возвращает логиты по выбрным токенам → **logit-space direction можно строить и измерять без activations**. Ограничение: наш trial-контракт не exposes logit bias, поэтому применение остаётся через weight-правку (factored slots) или через sampling-параметры; измерение — через paired margins.

**Практический путь:** собрать 50 пар (dense/sparse или pass/fail) на bench-промптах, извлечь логит-разницы по целевым токенам, получить direction в logit space, применить как weight-правку на QSA слоте и измерить paired margin/cost-per-correct. Это обходит blocker с hidden states и сохраняет контракт.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))