import io

NL = chr(10)
blocks = [
    ("Урок 149. Harm генерический: равномощный random-контроль даёт те же потери",
     "Random direction с Frobenius **0.010565869904034167** (адаптер `c88b4bd38a2ee22bb9898926`, job `69a2aac3…`) → reject, wins 0, losses **2**, ties 1, BF 2, "
     "51.8 s; те же base-pass регрессии (`word_sorting-0` 192→fail 490, `web_of_lies-0` 485→fail 500) что у fitted `c0cff4dd…` и sign-flip `d7aa1e07…`. ⇒ "
     "на L23-attn любая правка этой нормы ломает base-pass; направление не специфично. Грабль: compose отклонил scale 1 по norm budget — равную норму надо "
     "подбирать масштабом (0.05 здесь дал точно 0.010566)."),
    ("Урок 150. Сайт не ограничен L23: factored-слоты на всех 40 слоях",
     "`engine_info`: factored_slots для слоёв **0–39** (rank 4, input_dim 4096, output_dim 2048), editable_layers **[3,7,11,15,19,23,27,31,35,39]**, "
     "engine_layer 23, width 2048, max_context 524288 ⇒ прежний вывод «новые factored-инстансы только layer 23» отозван; захват L3/L7 запущен "
     "(run `0172191b…`) с целью кандидата с predicted shift < шума L3 **0.061638**."),
]
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    for title, body in blocks:
        f.write(NL + NL + '## ' + title + NL + body + NL)
print('ok')