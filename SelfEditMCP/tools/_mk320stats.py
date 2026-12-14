import json,pathlib
s=json.loads(pathlib.Path('trials/logic-fork/traj320_cross_run_stats.json').read_text(encoding='utf-8'))
rows=s['rows']
by_trial={}
for r in rows: by_trial.setdefault(r['trial'],[]).append(r)
lines=["# TRAJ-320 — 40 ног за окно: что действительно меняет поведение проверки","",
 "Артефакт: `traj320_cross_run_stats.json` (40 ног из 9 прогонов, один префикс checkpoint 1).","",
 "| группа | ног | медиана tok | медиана шагов | ноги с независимой проверкой |","|---|---|---|---|---|"]
for k,v in s['summary'].items():
    lines.append("| %s | %d | %s | %s | %d |"%(k,v['n'],v['median_tok'],v['median_steps'],v['with_independent_check']))
lines += ["",
 "## Интерпретация (измеренное, не предположение)",
 "- Маркеры независимой проверки (`random/product/itertools/enumerate`) распределены **по ветке, а не по весам**: в `10706d26` их носят обе ноги одной ветки (base и candidate) одинаково, в `cea7a6de`/`4781d603` — только int-ветка. Значит поведение «строить дифференциальный тест» управляется prompt-контекстом ветки, а не адаптером; сравнивать base против candidate внутри одной ветки корректно, а cross-branch — нет.",
 "- Медиана tok падает с 6939 (bare-реплики с большим wall) до 3835 (адаптер-руки с wall 3000–5000) — это эффект бюджета, а не правки.",
 "- Ни одна нога за 40 не выдала харнесс, проходящий независимый оркл, кроме единичных случайных попаданий в `07df8b7f`/`10706d26`; вердикт-флипов нет.",
 ""]
pathlib.Path('trials/logic-fork/traj320_cross_run_stats.md').write_text('\n'.join(lines),encoding='utf-8')
print('\n'.join(lines))
