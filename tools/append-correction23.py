from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

### Коррекция к части 23 (2026-12-13)
В строке про Llama-3-8B формулировка была двусмысленной. Правильно: Llama-3-8B-Instruct average accuracy **45.9 → 48.1** под Fractional Reasoning (GSM8K 78.9→80.1, MATH500 28.3→32.3, GPQA 45.9→48.1 по колонкам Table 1); Qwen-2.5-7B-Instruct **58.0 → 61.4**. Никакого «31.8» как результата Llama нет — 23.6 было значением «w/o Reflection» для Qwen.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))