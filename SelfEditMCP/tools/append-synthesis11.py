from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 11: читаемость ≠ чувствительность, и как это мерить (2026-12-13)

Источники: `ukc10014/cosmichost_mp` `activation_steering/attribution_patching.py`; Lyzhov et al. KL-then-steer (2406.15518); SteeringControl (2509.13450); V-Steer (COLM 2026); Wu «On representation steering»; Wang et al. hybrid linear attention (2507.06457); nnterp DeltaNet state tutorial; Gated DeltaNet-2 (2605.22791).

1. **Null на «читаемых» слоях объясняется.** Гипотеза авторов: слои с высокой probe accuracy не обязательно чувствительны; они **readable**, а не sensitive. Правильный измеритель — **per-layer attribution patching**: применять вектор по одному слою и мерить KL выходного распределения; слой-кандидат выбирается по KL-отклику, а не по decodability. Это ровно наша ошибка: L13/L37 давали win-сигнал из шума и не давали чувствительности.
2. **Порог KL как guard:** SteeringControl дискортирует направление при logit KL > 10% на Alpaca → у нас должен быть явный верхний порог вмешательства, чтобы «harm» не был единственным сигналом силы.
3. **KL-then-steer** учит модель быть невосприимчивой к side effects — наш случай (нет обучения) заменяется выбором слоя с высоким KL-откликом при малой норме вектора.
4. **GDN-правка теоретически возможна, но не для значений:** state per head `[key_dim, value_dim]`, delta rule вычитает текущее чтение перед записью; selective gating предотвращает catastrophic overwriting. Наш `ssm_out` — выходная проекция, т.е. мы干预 do read-out, а не state → правки в GDN меняют то, как состояние читается, но не что в нём хранится; согласуется с split-prefill (retrieval через KV).
5. **Prefill vs decode dose:** steering, калиброванный только на decode, при применении к длинному префиллу «multiply effective dose и wreck coherence» → у нас одинаковая правка действует и на префилле, и на decode; значит доза должна выбираться по iso-KL **на префилл-распределении**.

**Итог:** следующий измеритель — attribution patching с KL по слоям на реальных токенах дефекта; кандидат выбирается по чувствительности при малой дозе.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))