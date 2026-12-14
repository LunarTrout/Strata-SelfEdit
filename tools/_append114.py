import io

NL = chr(10)
lines = [
    '- Отсев до counted-триала теперь измерен и работает: per-site порог (`site-noise-table.json`), равномощный контроль того же сайта (L23 13.58 vs донор 4.63; L4 8.89 vs 5.03), ratio-consistency (`consistency-ratio.py`), exact-match стабильность (`answer-stability.py`, `screen-verdict.py`).',
    '- Вердикт-level выигрыш не равен exact-match: `6bc3123c` дал ta-0 ok против base fail, но gain 0/0 и REJECT (урок 110).',
    '- Повторы одного кейса не создают независимых base-ног (кэш case_key) → отсев использует разные кейсы (урок 109).',
    '- Единогласных кейсов при >=3 триалах только 22: 19 tie, 1 both_failed (`linguini-0`), 2 win (`raven`, `river`) (урок 103).',
]
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    for line in lines:
        f.write(NL + line)
print('ok')