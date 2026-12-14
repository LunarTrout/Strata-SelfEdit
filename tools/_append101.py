import io

NL = chr(10)
add = (NL + '- Fast-loop screening rule measured: identical adapter+input varied 55 vs 506 tokens (9x) and flipped the word_sorting verdict; require >=2 repeats and effects above that spread before any counted trial (lesson 98).' + NL +
       '- Cost baseline for comparisons: counted 5-case paired trial = 21119 tokens / 152.2 s; neutral edits are rejected pre-run.' + NL)
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')