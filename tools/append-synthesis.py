from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез: единая картина (связывает секции 1–15) (2026-12-13)

Дополнительные источники: Vompa «High-probability guarantees for linear accessibility in feature superposition» (2609.09556); Barin-Pacela et al. «Stop Probing, Start Coding» (PMLR v337); Csordás et al. (2408.10920); Li «Models Take Notes at Prefill» (2606.17107); Jo «Committed Before Reasoning» (2607.16451); Adwant «Subspace Collisions in Knowledge Editing»; Yu et al. LadderEdit; KAIST «Understanding LoRA as Knowledge Memory».

**Одна цепочка, объясняющая все наши нули:**

1. **Где решается.** Ответ «заметается» в префилле на позициях-агрегаторах и читается поздними head'ами; у агентов control живёт в последних ~12 блоках, mid-layer правки null. → наши правки на L3–L23 были не в том месте; GDN-канал вообще не переносит значения (retrieval только через attention KV).
2. **Почему линейный вектор не всегда работает.** Концепт может бытьpresent, но нелинейно заcodирован (crystallization gap): linear probe даёт AUC 0.507 там, где нелинейный находит его; SAE/linear probes проваливаются на композициях. → DiM-контраст (наша форма) имеет право провала поconstruction, а не по шуму.
3. **Почему несколько правок interfering.** Сумма rank-1 update'ов коллидирует в подпространствах (Subspace Collisions), поэтому нужны ортогонализации/нуль-пространство; отсюда наши harm-композиты и то, что TIES/DARE существуют именно из-за этого.
4. **Как получить гарантию сохранности.** Нуль-гейт-иды (шут = ровно 0) + проекция в нуль-пространство защищённых ключей + измеренный preserve-спецификацией (MIR-1). Без этого любой «win» может быть ценой других навыков.
5. **Как предсказать до прогонов.** LAP/A_lin (доступность концепта), analytic logit-shift prediction, UQ/margin гейты, Fishback KL ≈ ½δhᵀGδh. Это заменяет Our дозовые прогоны и делает скрининг дешёвым.
6. **Как мерить честно.** preregistered эффект, McNemar/Holm, size-matched random + permutation controls, blind evaluator, retention-нога, replay-flip с placebo. Наш win×2 из 4–5 смесей — это ровно то, что такие контролы отклоняют.
7. **Граница метода.** Запись весов лечит структурные дефекты и даёт умеренный прирост (0→22 pp, loops); способность требует supervision (rank-1 LoRA на worked solutions: 100%). Мы не обучаем → честная цель = устранение классов ошибок + сохранность, а не «фронтир».

**Следующий цикл в одной фразе:** найти дефект replay-флипом → проверить доступность концепта (LAP) → записать closed-form колоночную правку в late full-attention с нуль-гейтом и нуль-пространственной защитой → предсказать логит-сдвиг → прогнать против random/permutation/KL → один полный прогон с retention.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))