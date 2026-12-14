from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Глубокий ресёрч, часть 9: как предсказывать результат правки до прогонов (2026-12-13)

Источники: ozgung/weightprog v0.3.0 (Gemma 4 E4B / Qwen3.5 9B); suayptalha/wsr; AWE-bench (2612.06726); NCP (2611.13236); Billa «Predicting Where Steering Vectors Succeed» (2604.15557) + jb1999/lap-steering-paper; Jafari et al. «Mechanistic Indicators» (2602.01716); AlphaEdit (2410.02355) + его reproducibility study (2606.26783); OrthoEdit; MOSE; Gabrieli CAA (2312.06681); «Steering from Random Quotients» (EMNLP 2026); Thiergart Activation Addition.

1. **Точный предсказатель логит-сдвига без префиллов.** weightprog: `predict_logit_shift(states, edit)` — exact, **zero forward passes**; направление строится из logit-path good/bad, а не из средних активаций. Это заменяет наши дозовые прогоны: сначала предсказать сдвиг, потом один раз мерить поведение.
2. **LAP как фильтр сайтов.** A_mlp низкий → концепт ещё не представлен в residual stream и **никакой** метод steering не сработает; высокий A_mlp с низким A_lin = «crystallization gap» → difference-of-means провалится. Значит слой надо выбирать по LAP, а не по сетке вердиктов.
3. **Size-matched random controls обязательны.** weightprog сравнивает правку с 20 size-matched случайными правками и мерит side-effect KL на ~1000 позициях; результат: 0.000 wrong-version (base 0.292), correct 0.250→0.562 (ceiling), noise floor 1/48 против 20/48 у controls, KL 0.000091. Без matched control любой наш «win» неотличим от шума.
4. **AWE-bench success rule.** Записывается до прогонов: G ≥ 0.75 **и** retention ≥ 0.90 **и** collateral-гейт; 6 из 10 «сильных» прогонов проваливают retention/balance → один только gain считает неверные правки успехом. Наш критерий должен включать retention и collateral явно (у нас регрессия есть, collateral-KL нет).
5. **Гарантия сохранности — нуль-пространство.** AlphaEdit: Δ′K₀ = 0 ⇒ (W+Δ′)K₀ = WK₀, т.е. правка математически не трогает защищённые отображения; OrthoEdit/MOSE дают ортогональные/умножительные формы с сохранением норм. Оговорка из reproducibility study: гарантия держится только если locate-шаг нашёл верный ключ; при неверной цели ортогональность к неверному подпространству. Значит сначала подтверждаем целевой ключ replay-флипом, потом проектируем правку в его нуль-пространстве.
6. **Sample complexity контрастных пар.** DiM шумит от полисемии пары (тема, стиль, длина); сотни разнородных пар снижают шум; 100+/− для построения и отдельный набор для оценки. Наши 1–2 пары — заведомо шумовой режим.
7. **Операторы правок в literature стандарт.** wsr: `scale`, `scale_rows`, `gain`, `noise`, `orth` (`W ← W − α·u uᵀ W`), `delta`; `check_edit` валидирует бесплатно, `run_model` тратит один префилл из бюджета (пример: 10 проходов на 16 practice items). Бюджет диагностики мал, но именно проходы, а не вердиктные прогоны.

**Протокол конструирования (замена нашего свипа):** LAP-фильтр слоя → locate через replay-flip → направление из logit-path/границы good-bad → правка в нуль-пространстве защищённых ключей на выбранных колонках late full-attention слоя → предсказать логит-сдвиг analytic → проверить против size-matched random control и KL → только затем один полный прогон с retention/collateral гейтом.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))