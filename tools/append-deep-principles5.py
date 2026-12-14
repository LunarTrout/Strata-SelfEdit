from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Глубокий ресёрч, часть 5: как проверять правку, а не угадывать (2026-12-13)

Источники: Vicentino «The Lever Is Late» и extended/bidirectional (zenodo 20534218, 20672840), decision-locator; ReplayRCA (2610.41025); RCAreplay; agent-bisect; stepback; Counterfact; CoDA (ACL Findings 2026); margin-gated intervention (AACL 2026); COMPASS; ReDeEP.

1. **Правка должна быть task-matched.** У агентов «finish»-направление не генерическое: coarse mean не значим, эффект держится только на donor'е, подобранном под задачу; рычаг поздний и двусторонний (может и тормозить действие). Значит наши uniform-векторы по слоям — заведомо слабая форма; нужен donor из пары, различающейся именно нужным решением.
2. **Метрика causal repair с плацебо.** ReplayRCA/RCAreplay: восстановление мира перед шагом k, замена ровно одного действия, N продолжений; **placebo** = повтор оригинального действия тем же механизмом; causal repair = разница. Без плацебо любой «flip» может быть шумом replays. Наш `fork_workspace_trial`/`prepare_local_replay` обязан включать placebo-ногу.
3. **Gate по уверенности, а не всегда.** Margin-gated и CoDA показывают: вмешательство должно срабатывать только когда margin/entropy указывает на конфликт; indiscriminate правки портят уже верные ответы. Our правки применяются всегда → часть эффекта теряется и появляется harm.
4. **Поздний блок committing — единственный измеренный рычаг для «дописать артефакт».** На Qwen3.6-27B/SWE-bench Pro n=12 positive headline depends on task-matched donor; проверка обязательна реальным generation, не только ΔP.
5. **Проверка перед прогоном:** entropy/margin прокси ловят конфликт до генерации; это дешёвый скрининг вместо 300-секундных trials.

**Обновлённый протокол поколения:** (1) найти шаг i* через replay с placebo; (2) собрать task-matched donor из этой пары; (3) править поздний commitment-блок attention-канала; (4) включать gate по margin; (5) критерий — causal repair выше плацебо + сохранение регрессий; (6) только потом полный прогон и retention.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))