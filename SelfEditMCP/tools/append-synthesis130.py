from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 130: прогноз retention опровергнут — layer 19 ломает passing ногу (2026-12-13)

`f8ce5d4edfdbbce4dba3a5a2` (адаптер `5023bec5…`, blk.19, dose ratio 0.1016): 4 пары до early stop на loss — **tie 1, both_failed 2, loss 1** (`time_arithmetic-1`: base pass → candidate fail), `tokens_saved_on_joint_pass = −107` (стоимость выросла), proof подтверждён, 99.3 s. Прогноз «retention шести passing-ног» **опровергнут**: gentle-доза на layer 19 вредит.

**Проверка пригодности preserve-ограничения:** `tools/check-protected-usefulness.py` — нормы снапшотов ненулевые и различимы: L19 source 10.88 / donor 10.64 / protected 11.80; L27 5.34 / 6.16 / 6.22; L35 7.35 / 8.55 / 8.19 → protected-состояния **пригодны** как constraint, хотя измеренный distortion был ~5e-15 (правка их не двигала). Значит нужен предиктор «двигает целевую разность, не трогая protected», и он проверяем на этих нормах без GPU.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))