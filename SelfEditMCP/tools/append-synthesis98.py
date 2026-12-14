from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 98: строгий grader занижает baseline с 0/6 до 4/6 (2026-12-13)

Сбалансированный diagnostic `521f04975657b76f80259f6d` (6 независимых семейств, cue в промпте): strict вердикты — **0 pass из 6**; offline извлечение boxed даёт **boxed_match True у 4**: `web_of_lies-1` ('no, yes, no'), `dyck_languages-0` ('11'), `boardgame_qa-0` ('disproved'), `time_arithmetic-0` ('[Emma, Lily]'). Провалы содержательные: `word_sorting-0` boxed '4' против gold '2'; `linguini-0` boxed 'talam' против gold 'talàm' (акцент/нормализация).

**Выводы:**
1. Реальная baseline-уверенность на этих кейсах ≈ **67%**, а не 0% → все过往 сравнения кандидатов на строгих вердиктах имели систематическое занижение обеих ног; смещение зависит от формы вывода, а не от способности.
2. `linguini-0` показывает второй класс артефакта — **нормализация юникода**; нужно либо declared normalization, либо grader с tolerant matching (target unchanged).
3. Практическое правило: любой пакет должен携带 extraction-ногу и сообщать обе цифры (strict 0/6 vs extracted 4/6); promotion по-прежнему требует absence of proof и retention, но measurement noise теперь измерен.

**Артефакты:** `tools/peek-balanced.py`, манифест `balanced-dual-baseline.json`, bundle `8bb6795e…`.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))