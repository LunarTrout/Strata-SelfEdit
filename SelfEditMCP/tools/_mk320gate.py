import pathlib
pathlib.Path('trials/logic-fork/traj320_gate_semantics.md').write_text("""# TRAJ-320 — что именно требует гейт переноса (прочитано из research_gate.py:120-165)

`evidence(root, local_trial, candidate, parent, runtime)` требует от local-триала:
1. `adapter_id == adapter_id подачи`, `target_parent` совпадает, `bundle.promotion == "diagnostic"`;
2. `summary.identity.trial_runtime == текущий runtime` и `summary.research_protocol == "paired-evidence-2"`;
3. **каждая пара должна быть win или tie и не cached** (иначе `Local replay must be fresh, clean and loss-free`);
4. градеры пара должны быть строгими (`contains/nonempty/regex/numeric` запрещены);
5. **минимум два свежих win на идентичном local replay + отдельный passing regression-контроль** (`Need two fresh wins ...`).

## Измеренные факты (новые)
- `tools/_scan320wins.py`: из 714 триалов с summary **94 содержат хотя бы один verdict=win**; `tools/_scan320gate.py`: **27 триалов с >=2 win**, но **ни один** не одновременно satisfies текущий protocol (`paired-evidence-2`) и runtime (`fd9ff14b…`). Значит мой нулевой класс правок не «недооценён»: для переноса нужны свежие win под текущим рантаймом, а старые win живут в другом протоколе.
- Почему `de79cc99` (clean, 3/3 both_failed) не подошёл: вердикты must be win/tie, both_failed их не даёт. Гипотеза «оба failed ⇒ годится как evidence» неверна, это читаемо из кода гейта.
- Артефакты: `traj320_win_inventory.json`, `traj320_gate_candidates.json`.

## Вывод для следующего хода
Путь переноса закрыт до появления хотя бы двух свежих win под рантаймом fd9ff14b с строгим верификатором. Механизм должен меняться так, чтобы давать flip вердикта (candidate pass / base fail), а не «both failed»: текущие правки (L23 attn_output направление, GDN L16/L22 ssm_out) систематически меняют reasoning, но не вердикт.
""",encoding='utf-8')
print('ok')
