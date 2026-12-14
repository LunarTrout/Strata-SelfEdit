import io

NL = chr(10)
lines = [
    '- Шестой инстанс (`096ad1ec…`, blk.7 alpha 3) в свежем quick_eval дал тот же паттерн: wins 0 / losses 1 (`word_sorting-0`: base 192 «2» → candidate 292 «Final answer: 12») / ties 1 / BF 2, 39.2 s ⇒ ответ-produced-rate (0.529→0.765) не предсказал вердикт и отозван.',
    '- Итог по механизму: все шесть output-side инстансов (0.05/0.02/0.005/0.001/−1 и blk.7 α=3) perturbing-нейтральны или вредны; новые factored-инстансы возможны только на layer 23, а fit/analyze требуют input-строк, которых захват не пишет.',
]
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    for line in lines:
        f.write(NL + line)
print('ok')