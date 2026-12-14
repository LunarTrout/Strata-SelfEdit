import io

NL = chr(10)
lines = [
    '- Шум quick_eval измерен: один и тот же `728a5e09…` (6 кейсов, off) дал 0 wins / 0 losses / 3 ties / 3 BF (53.5 s) и 0 / 1 / 2 / 3 (65.8 s); `word_sorting-0` сменил tie (200) на loss (69) ⇒ вердикт-метрика шумит минимум на один вердикт; требование — два совпадающих набора.',
    '- Офлайн-таблица парных дельт (`paired-delta-table.py`) не предсказывает свежий прогон: исторический net +9 у лидера не воспроизвёлся.',
]
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    for line in lines:
        f.write(NL + line)
print('ok')