import io

NL = chr(10)
add = (NL + NL + '## Урок 78. Детерминированный пред-прогонный гейт `consistency-ratio.py`' + NL +
       'ratio opposite/within: CAA 1.612532 / [2.282586, 3.254275] → 0.7064 / 0.4955 → REJECT_incoherent_or_no_signal; credulity 1.48302 / 2.409695 → 0.6154 → тот же verdict. ' +
       'Оба класса ранее дали wins 0 в харнессе ⇒ гейт согласован с исходом и стоит 0 GPU (только норм-вызовы make_direction).' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')