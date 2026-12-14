from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Глубокий ресёрч, часть 4: наши нули предсказаны, и где настоящий рычаг (2026-12-13)

Источники: Afendulev et al. «What Attention Recalls and Recurrence Controls in Hybrid LMs» (2609.04434, Qwen3.5 GDN + Falcon-H1); Kale et al. «The Key Handoff» (2609.32942); Cheng et al. «The Token Before the Value Is the Key» (2609.15545); CoDA (ACL Findings 2026); Tan et al. «Steering off Course» (2504.04635) и reliability study (2407.12404v5); Zhou et al. ARC information-processing decomposition (EMNLP 2026); NAACL 2025 «Fluid Intelligence Deficiency: ARC»; Wang et al. «Routes of Reasoning» (2611.05919); REFLECT (2606.09071); Claim Laundering (2610.25947); «The Lever Is Late» (openinterp); agent-bisect / causal-agent-replay; Yap 35B MoE SAE study (2603.16335).

1. **GDN-канал не переносит значения.** В гибридах точный retrieval живёт только в attention KV (64–98% полной точности) и обваливается в ноль при recurrent-only; recurrence несёт язык/persona/режим ответа (3–5×, язык 70–80%). ARC-сетка — это перенос значений, поэтому правки GDN-слоёв **не могут** улучшить содержимое сетки: наши flat/harm на GDN-сайтах предсказаны архитектурно.
2. **Steering вообще редко даёт способность.** Функциональные векторы восстанавливают 5-shot результат лишь в 20% комбинаций модель-задача (52% с полным поиском гиперпараметров); «Steering off Course» фиксирует низкую надёжность. Наши ~100 нулей — не аномалия, а ожидаемый режим.
3. **ARC —fluid intelligence, не знание.** Разложение на encoding/transformation/construction показывает провал в построении нового правила; правки активаций не добавляют новый алгоритм. Значит цель «научить сетке» через вектора нереалистична; реалистично — уменьшать конкретный класс ошибок (обрыв, упаковка, повтор-циклы).
4. **MoE-рычаг = эффективность, не способность.** Редактирование router scores сокращает токены на медиане 30.4% (до 63.3%) при потере точности ≤0.5 pp и иногда +2.1–3.3 pp на AIME; но boosting экспертов точность не улучшает. Полезно только как контроль длины/повтор-циклов, и только для выбранных по развитию экспертов (random-правки вредят в 14 из 16 settings).
5. **Терминационный рычаг «поздний» и каузально инертный.** У агентов вердикт «готово» линейно декодируем (AUROC 0.81–0.91), но инъекция его не спасает;/causally lever живёт в позднем action-commitment блоке, task-matched. Вывод: ранние правки «решения» не сработают; искать надо поздний блок committing записи артефакта.
6. **Правильный метод локализации — replay-интервенция.** REFLECT: earliest decisive error step i* определяется таргетированной интервенцией с сохранением префикса и проверенным flip; magnitude alone врёт, потому что ресемпл k перекатывает и downstream. У нас есть `prepare_local_replay`/`fork_workspace_trial` → нужно строить гипотезы правок **изVerified flip**, а не из вердиктных пар.
7. **Оshipping ключ-значение:** «The token before the value is the key» и handoff-слой показывают, где именно происходит перенос; правки надо целить в block update u_ℓ(p) с RMS-matched donor'ом, а не в весь ssm_out/attn_output.

**Практический план следующего поколения:** (a) найти i* через replay-flip на нетронутых кейсах; (b) править attention-канал (не GDN) в поздних блоках commitment; (c) использовать RMS-matched donor updates и MoE-router только для контроля длины; (d) критерий — Verified flip + сохранение регрессий, а не одиночный вердикт.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))