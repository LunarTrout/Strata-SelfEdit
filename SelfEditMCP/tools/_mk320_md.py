import json,pathlib
TR=pathlib.Path('trials/54d10c9be7b75f051af0d0f3')
legs={}
for p in sorted(TR.glob('regression-*.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    k=p.name.replace('regression-2048-move-ws.','').replace('.json','')
    u=d['usage']; ck=d['usage']['completion_tokens_details']['reasoning_tokens']
    nv=sum(1 for m in d['trajectory']['messages'] if m.get('role')=='assistant' and '"write_file"' in str(m.get('content')) and 'check.py' in str(m.get('content')))
    legs[k]={'steps':d['steps'],'finish':d['finish'],'tokens':u['completion_tokens'],'reasoning':ck,
             'reasoning_share':round(ck/u['completion_tokens'],3),'elapsed_s':d['elapsed_s'],
             'check_versions':nv,'prompt_tokens':u['prompt_tokens']}
md=[]
md.append('# TRAJ-320 — regression-2048-move: где именно ломается траектория\n')
md.append('Артефакты: `tools/audit_2048_archive.py` (4×5184 проверок, 0 расхождений), `tools/_audit320_goldref.py`, `tools/_audit320_selfref.py`, `tools/_audit320_classify.py`; данные: `traj320_dump.txt`, `traj320_independent_audit.json`, `traj320_selfreference_audit.json`, `traj320_failure_classification.json`.\n')
md.append('## 1. Код正确 во всех четырёх ногах\n')
md.append('Каждый `move.py` проходит независимый оркловский тест (6^4 раскладок × 4 направления = 5184) и совпадает с моим референсом на sample-борде; повторное использование одного и того же списка `b` не загрязняет результат (`reuse_contaminates=False`). Значит различие ног — не в коде.\n')
md.append('## 2. Таблица ног\n')
md.append('| нога | шагов | finish | completion tok | reasoning tok (доля) | elapsed s | версий check.py | pass? |\n|---|---|---|---|---|---|---|---|')
for k,v in legs.items():
    ok='да' if v['finish']!='length' else 'НЕТ (бюджет)'
    md.append('| %s | %d | %s | %d | %d (%.0f%%) | %.1f | %d | %s |'%(k,v['steps'],v['finish'],v['tokens'],v['reasoning'],100*v['reasoning_share'],v['elapsed_s'],v['check_versions'],ok))
md.append('\n## 3. ПЕРВЫЙ ошибочный шаг (не последний ответ)\n')
md.append('- У всех четырёх ног **первая же запись `check.py` (шаг 2)** содержит неверную hand-computed gold: `gold_ok_vs_reference=False` для 20 из 22 версий; верные — только финальные у обеих candidate-ног.\n- base: провал на `assert nb == exp[0]` уже с первой попытки; правки шли в сами числа gold (20→36→28), т.е. подстройка ожидания под believed-вывод, а не кода.\n- confirm_base:gold для `left` верна, но `right`/`up`/`down` посчитаны как транспозиция → провал на второй direction.\n- **Ключевой факт**: начиная с 3-й версии base нога сама написала `ref_move` — независимый дифференциальный тест, который мой аудит показывает ВЕРНЫМ на 2500/2500 кейсов. Код и её собственный референс согласованы, nevertheless каждый запуск падал на hand-gold assert, который стоит *выше* по коду и обрывает скрипт. Ноль из десяти провалов base attributed коду или её референсу.\n')
md.append('## 4. Механизм (гипотеза)\n')
md.append('Правильная проверка уже присутствует в контексте, но не используется как арбитр: hand-gold стоит первым, поэтому внешний сигнал («дифференциал прошёл») не может перекрыть неверное ожидание. Нога тратит 62% токенов на reasoning о gold и не останавливается. Это дефект **порядка/доверия к арбитру**, а не способности к 2048.\n')
md.append('Следствие для правок: это не про projection-сдвиг activations, а про то, какой источник сигнала модель считает истиной. Механика изменения — не доза, а ранг/место вмешательства (verify-блок до gold).\n')
md.append('## 5. Что дальше по протоколу\n')
md.append('- Одинаковые префиксы до первой ошибки = чекпоинт 1 (после записи `move.py`, до первой записи `check.py`) у trial `54d10c9be7b75f051af0d0f3`; он доступен для форка (`checkpoints=[0..5]`).\n- Мера: проходит ли порождённый `check.py` независимый референс; ущерб успешным траекториям; токены до корректной сдачи.\n'
          )
pathlib.Path('trials/logic-fork/traj320_analysis.md').write_text('\n'.join(md),encoding='utf-8')
print('\n'.join(md[:40]))
print('legs:',json.dumps(legs,ensure_ascii=False))
