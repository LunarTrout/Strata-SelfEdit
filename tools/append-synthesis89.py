from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 89: модель решает эти кейсы — провал был артефактом грейдера (2026-12-13)

Cue baseline `63064c36280fe791f768cf70` (prompt + «write the final answer inside \\boxed{}»): все три вердикта fail, но `tools/peek-cue-legs.py` показывает **boxed match gold = True для всех трёх**: `web_of_lies-0` → `\boxed{no, no, no}`; `word_sorting-1` → `\boxed{justifications, pristine, pvc, …}`; `boardgame_qa-0` → `\boxed{disproved}`. Токены выросли (608/1973/2862 против 327/1386/2133 без cue).

**Причина fail:** `exact_answer` сравнивает `normalize(output) == normalize(expected)` по **всему** выводу, включая reasoning; `final_line` даёт `\boxed{...}` → normalize не равен gold. Значит **модель решает** эти кейсы, а наш strict grader систематически занижает — это measurement artifact, а не провал reasoning.

**Действие (чиним измерение, не подменяя тест):** создан манифест `cue-extraction-diagnostic.json` с target без изменений и тройкой грейдеров `exact_answer` + `contains` + `regex(pattern=\\boxed\{([^}]*)\})`; baseline отправлен: **trial_id `bcae6de85338a8f1069b1a46`**, bundle `1af20b27…`, wait_seconds 0. Ожидание: regex-нога.pass на всех трёх → подтверждение артефакта и корректная baseline-уверенность для будущих сравнений.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))