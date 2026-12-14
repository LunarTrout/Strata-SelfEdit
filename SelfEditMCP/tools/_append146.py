import io

NL = chr(10)
blocks = [
    ("Урок 141. harm-критерий в предпрогонном гейте",
     "`tools/fit-gate.py` получил порог predicted_shift ≤ шума сайта (L23 3.646370): direction `b7e73f6e…` (err 0.0099, predicted 5.037763) → "
     "REJECT `GENERIC_HARM_RISK`, что совпало с измеренными losses **2** у `c0cff4dd…`; equal-norm control (0.095435) → REJECT по отсутствующему fit err. "
     "Сбой воспроизведён (`TypeError` при err=None) и исправлен минимальной правкой форматирования."),
    ("Урок 142. Доза частично влияет на harm, но не создаёт выигрыша",
     "То же направление с Frobenius **0.004226** (адаптер `37b55517…`, job `99d02d0e…`) → inconclusive: wins 0, losses **1**, ties 2, BF 3, 60.6 s; "
     "регрессия `word_sorting-0` осталась (base pass 192 → fail 182), `web_of_lies-0` стал tie. Против F **0.010566**: losses **2** (`c0cff4dd…`, 43.0 s) и "
     "sign-flip losses **2** (44.6 s). ⇒ 2.5× меньшая доза убирает один вердикт, ни одного win не даёт."),
    ("Урок 143. Сайт L13 в диагностике инертен",
     "fit на L13 (`036bcfff…`, err 0.0099, predicted 0.917308 против шума 0.270507 = 3.39×) acompанован реализованным эффектом вмешательства **0.0** "
     "(||sham.L13.after − base.L13.before||) ⇒ плечи diagnostic-прога не меняют состояние L13; предиктор там невалидируем и безопасного кандидата не даёт."),
]
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    for title, body in blocks:
        f.write(NL + NL + '## ' + title + NL + body + NL)

with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write(NL + '- Гейт теперь отвергает direção с predicted > шума сайта; проверено: 5.037763 → REJECT (совпало с losses 2), control 0.095435 → REJECT (нет fit err).\n')
print('ok')