from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 43: LED — exploration collapse и доступный boost-класс (2026-12-13)

Источник: Tan et al. «Restoring Exploration after Post-Training: Latent Exploration Decoding» (2602.01698), код github.com/AlbertTan404/LED; 5 моделей 4B–32B (dense+MoE), 6 бенчей, sampling temp=0.6/top-p=0.95/top-k=20, max 32768 токенов.

**Факты:**
1. RL post-training вызывает **exploration collapse**: финальный posterior становится low-entropy, temperature sampling перестаёт повышать pass@n (slope α становится отрицательным у MiMo/Qwen3-T); при этом **intermediate layers сохраняют энтропию** (latent entropy reservoirs).
2. **LED** (training-free): early-exit posteriors из intermediate слоёв → top-k фильтрация по финальному posterior → cumulative sum по глубинам → выбор конфигурации с **максимальной энтропией**; parameter-free confidence criterion = max top-1 probability; exploration только в DeepThink фазе (>90% токенов).
3. **Эффект:** +0.61 pp pass@1 и +1.03 pp pass@16 (avg 0.67/0.92), длина практически неизменна (10834→10923, <1%), overhead negligible; DoLa/ST/ST-G хуже по pass@16 при сохранении pass@1.

**Перенос на нас:** наша модель — thinking LRM с детерминированной неверной сеткой → гипотеза exploration collapse применима; но LED требует early-exit posteriors, чего в нашем sampling-контракте нет (только temperature/top_p/top_k/min_p) → **доступная часть**: sweep температуры с измерением pass@n на 16 прогонах и выбор режима, где α>0; это baseline-нога для любого адаптера. Adapter-класс должен добавлять то, чего decoding не даёт: strictness direction на delimiterslayer 23/27.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))