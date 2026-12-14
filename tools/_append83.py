import io

NL = chr(10)
add = (NL + NL + '## Урок 83. Promotion-нога перегенерирует base: кэш не переиспользуется между режимами' + NL +
       'baseline-триал 442c4129: base_reused 4, base_generated 1, tokens_spent 2999. Candidate-триал c9f84885e9bd1f6d5f5052ef на том же bundle 9f670af0: base_generated **5**, base_reused 0, tokens 19305, 136.4 s; вердикты wins 0 / ties 2 («both passed») / both_failed **3** (boolean_expressions-0, word_sorting-1, web_of_lies-1), losses 0, adapter_mismatch false. ' +
       '=> web_of_lies-1,pass в baseline-триале стал fail в promotion-триале (на обеих ногах) — поэтому ABBA-ноги расходятся и win не подтверждается; сравнивать нужно вердикты внутри одного триала, а кэш base между режимами не работает.' + NL)
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')