import io

NL = chr(10)
lines = [
    '- MoE-канал измерен причинно: donor-подмена строки роутера layer 23 меняет выбор экспертов (shared 8 → 3), но router_effect.l2 3.7921 не превосходит rollback-контроль 4.6343 при drift scale 9.2685 ⇒ сигнала нет (урок 124).',
    '- Predictive accuracy ретроспективного предсказателя quick_eval = 35/33 (0.515) ⇒ порог ratio 0.6 недостаточен как гейт; требуется учёт кейсов без base_passed и обрыва по max_tokens (урок 123).',
    '- Оракл: ~77% non-pass ног содержат gold-строку, поэтому loss-вердикты проверяются relaxed-extraction' ' (word_sorting-0: base «2» против candidate «3» — потеря реальная).',
]
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    for line in lines:
        f.write(NL + line)
print('ok')