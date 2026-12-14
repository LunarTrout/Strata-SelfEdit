from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 2: прикладной алгоритм правки (2026-12-13)

Источники: Jiang et al. AlphaEdit (2410.02355); OrthoEdit (2026.tacl-1.51); Adwant «Subspace Collisions» (Gram-Schmidt + normalize + satisfy constraint); S0ra-ai/Machaon (`rank1_constrained(W, k, v, preserve=keys, max_rel_norm=0.02)`).

**Пошагово для нашего ранга-4 слота:**
1. **Ключи.** Собрать `K_0` — protected activations (retention промпты) на целевом слое; `k_*` — key дефекта с replay-flip; `v_*` — желаемый value.
2. **Направление.** Начальный `u_0` из механизма (DiM/contrast или closed-form target), затем ортогонализация по Gram-Schmidt против всех предыдущих `u_j`, нормализация.
3. **Проекция.** Δ в joint null space `K_0 ∪ K_prior` (OrthoEdit: `Δ_safe = Δ·P_null`; AlphaEdit: `(W+Δ')K_0 = WK_0`).
4. **Ограничение нормы.** `max_rel_norm ≈ 0.02` у Machaon —我们的 дозовые окна (α=0.05 от ||y|| при s≈1.0–1.7) сопоставимы; это даёт независимую калибровку величины, а не подбор по вердиктам.
5. **Композиция.** Для нескольких правок — OrthoEdit-проекция на ортогональные подпространства вместо сложения, иначе collide.

**Экспликация наших результатов:** наши harm-композиты = отсутствие ортогонализации; flat = правка не в том месте/подпространстве; «win» без controls = структурная значимость не доказана.

**Инструментарий Exa:** search теперь rate-limited (`exaApiKey` в `C:\\Users\\epicc\\.pi\\agent\\web-search.json` или `EXA_API_KEY`) — для непрерывного ресёрча нужен ключ, иначе остаётся direct fetch arxiv/openreview/repo.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))