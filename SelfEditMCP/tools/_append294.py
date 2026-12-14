import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 294: chunked prefill — variance-рубка на уровне измерения (sd ↓ ~3×)
- Тот же скрин (f31183d0 × scale5 flip, multistep 643 токена, N=8) с **--chunk 4096**
  (tools/_screen_diff8_chunk4k.py, артефакт trials/evolution/diff-margin-chunk4k.json):
  - real: mean_diff **−0.001**, sd_diff **0.305** (было 0.995 при chunk по умолчанию),
    margin_base 0.306–1.302
  - random: mean_diff −0.430, sd_diff **0.958** (было 1.320), margin_base 0.047–2.805
  ⇒ шум реального плеча упал в ~3 раза; недетерминизм частично артефакт мелкого chunking,
  а не только движка (уточнение урока 251).
- Дифференциал всё ещё не отделим (real mean ≈0 vs random −0.43 при sd 0.31/0.96), но
  порог различимости для будущих скринов можно снижать при фиксированном chunk 4096 —
  это measurement-level улучшение, не доза.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 294')