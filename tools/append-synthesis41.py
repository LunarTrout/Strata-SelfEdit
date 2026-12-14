from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 41: sampling-ветка — доступный boost без адаптеров (2026-12-13)

Источники: gsm8k-self-consistency (Qwen2.5-1.5B: **68.0% greedy → 80.5% majority vote over 10 samples**, correct answer присутствует в 93.5% сэмплов → bottleneck — selection); «Long-Context Generation Is a Sampling Problem» (2611.22148): top-nσ 1.3 = 40.2% против temperature-1 39.6% на AIME/HMMT, а top-p 0.95 падает до 27.4%/39.2%; Selective Temperature (2510.01218): потеря точности от sampling происходит на **sensitive decoding positions**; Multi-sample temperature optimization (2502.05234): correlation 0.9998 между предсказанной и лучшей температурой; Systematic Optimization (2509.07238): оптимальные конфиги по моделям (temp 0.1–0.4, top-p 0.85–0.98); Snell: на medium beam > BoN, на hardest — прироста нет.

**Что это значит practically:**
1. Наш trial-контракт поддерживает `sampling` (temperature, top_p, top_k, min_p, penalties, seed) → **мы можем измерять sampling-boost без адаптеров** и использовать его как обязательный baseline для любого adapter-кандидата при равном бюджете.
2. Ключ — **selection**, а не генерация (93.5% contain correct): значит наш adapter-класс должен улучшать выбор/верификацию (VerifySteer strictness direction), а не «добавлять знание».
3. Greedy обычно лучше на reasoning; если мы сравниваем adapters, режим должен быть зафиксирован (наш контракт требует max effort + stop).

**Итог:** добавляем в контракт «sampling baseline нога» (top-nσ 1.3 / selective temperature) как минимум, который обязан beating'аться адаптером, иначе кандидат не продвигается.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))