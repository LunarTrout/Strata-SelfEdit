import pathlib
pathlib.Path('trials/logic-fork/traj320_transfer_log.md').write_text("""# TRAJ-320 перенос на внешние градеры (bbeh23, quality vs economy отдельно)

1. `6a82e1832f12bac668480cc3` — **invalid на research_preflight**, error: `Provide experiment.source_family`. Прогон не выполнялся, ног нет. Критерий сохранён: манифест `trials/manifests/bbeh-paired-regressions.json` (boolean_expressions-0, dyck_languages-0, linguini-0 held_out; max_tokens 8192, effort max, budget 120000), adapter `6e1ec7109c68cc3acd0f6f93` (GDN blk.16.ssm_out, shift 0.999).
2. Минимальная обратимая правка: копия манифеста с полем experiment -> `trials/manifests/bbeh-paired-regressions-expr.json` (`source_family` = bbeh23 arXiv 2502.19187v2, `local_trial: true`). Исходный манифест не изменён, ораклы/гейты не тронуты.
3. Повторный контроль: `45d53c54939bacb59c8e94ea`, bundle `61e2da99…`, статус queued, wait_seconds=0.

Мера при чтении результата: отдельно (a) качество — passed/losses/wins по кейсам с внешним_contains-градером и held_out linguini-0; (b) экономия — tokens_spent против token_budget и finish по ногам. Both-legs обязательны к просмотру до выбора следующей правки.
""",encoding='utf-8')
print('ok')
