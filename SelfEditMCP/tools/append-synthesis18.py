from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 18: наша topology — не экзотика, и как её валидировать симметрично (2026-12-13)

1. **Unified output bucket принят в проде.** Qwen3.6-27B abliteration использует единый «attention-output bucket» из `GatedDeltaNet linear_attn.out_proj` (48 слоёв) и `self_attn.o_proj` (16 слоёв), merged в BF16 с orthogonal projection + winsorised refusal vectors. Это ровно наша форма (`ssm_out` + `attn_output` как buckets) → our intervention space легитимен; ограничение — доза/знак, а не topology.
2. **Симметричная валидация обязательна:** ablation (−) должно рушить метрику, amplification (+) поднимать; у них 62→5 и →77 при matched-KL null control. Наше правило: кандидат проходит, только если **оба знака** дают ожидаемый эффект и KL в пределах guard; одиночный win — шум.
3. **Per-input layer selection** (+55/+86% steerability) реализуется у нас через `route_select` по токенам реального дефекта; выбор слота на кейс, не один слой на все.
4. **Гибрид-steering пакеты** (Vdmrl) подтверждают: direction = mean(target − source), знак scale определяет направление движения; our factored slots — тот же объект с rank-4 бюджетом.

**Итоговый контракт поколения:** route_select по 10 QSA слотам → DiM по агрегированным парам (не 1–2) → ρ-доза 0.1–0.3 → симметричная проверка знака через `answer_margin` → matched-KL control → один полный trial с retention.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))