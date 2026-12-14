import json,pathlib
s=json.loads(pathlib.Path('trials/logic-fork/traj320_signal_all.json').read_text(encoding='utf-8'))['summary']
lines=["# TRAJ-320 — новая мера прогнана по всему окну: разделении снова нет","",
"`tools/signal320.py` → `traj320_signal_all.json` (45 ног, внешний референс, метрика = gold-accuracy + harness_ok).","",
"| группа | ног | harness_ok | разрешимых пар | верных | gold_accuracy |","|---|---|---|---|---|---|"]
for k,v in s.items():
    lines.append("| %s | %d | %d | %d | %d | %s |"%(k,v['legs'],v['harness_ok'],v['resolved_pairs'],v['correct_pairs'],v['gold_accuracy']))
lines += ["",
"## Коррекция прошлого артефакта (`traj320_arbiter_signal.md`)
Наблюдение «candidate 4/4 и 2/2 = 100% против base 0» было **малой выборкой** (всего 6 пар). По всему окну gold_accuracy практически идентична: base 0.875, candidate 0.871 (разность 0.004), harness_ok 5/28 против 2/17 — в пределах шума при таких n. Значит и эта мера не разделляет ноги; вывод «есть различимая сигнатура» отзывается.",
"",
"## Что остаётся твёрдым
1. Кодовая компонента исправна (40/40 agreement с референсом) — отказ всегда в gold/процедуре, не в вычислении.
2. Бюджетные артефакты измерены и устранены (wall>=4000, max_steps>=3).
3. Пять адаптеров разных классов + prompt-ветки дают нулевое разделение по трём независимым мерам (вердикт, harness_ok, gold_accuracy). Это уже не 16 шумных точек, а систематический null по классу.",
""]
pathlib.Path('trials/logic-fork/traj320_signal_all.md').write_text('\n'.join(lines),encoding='utf-8')
print('\n'.join(lines))
