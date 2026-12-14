import io

NL = chr(10)
blocks = [
    ("Урок 138. Равномощный контроль и противоположный знак измерены офлайн",
     "`tools/make-random-control-proposal.py` (seed 7) строит направление с теми же нормами, что sham-fit `b7e73f6e…` (l2_left 1.0, l2_right 0.211317); "
     "predict-edit-shift на том же input даёт **0.095435** против **5.037763** у реального направления = **52.8×** слабее, ratio к шуму L23 (3.646370) **0.026**. "
     "Инверсия знака (`negate-b7e73f6e.json`) оставляет величину **5.037763** — знак меняет направление, а не масштаб ⇒ величина определяется направлением, "
     "и контроль обязан измеряться обеими операциями до прогонов."),
]
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    for title, body in blocks:
        f.write(NL + NL + '## ' + title + NL + body + NL)

with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write(NL + '- Контроли до прогонов: random (0.095435, 52.8× слабее реального), sign-flip (та же величина 5.037763) — `tools/make-random-control-proposal.py`, `negate-b7e73f6e.json`.\n')
print('ok')