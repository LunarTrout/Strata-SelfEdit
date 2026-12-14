import io

NL = chr(10)
blocks = [
    ("Урок 139. Пройденный метрический гейт не гарантирует безопасность",
     "fit-предложение `b7e73f6e…` (err 0.0099, predicted 5.037763 ≈ реализованному 5.088140) было собрано в адаптер `c0cff4ddb57be94a8940302c` "
     "(Frobenius 0.010566) и отвергнуто скринингом job `adb7d837…`: reject, wins 0 / losses **2** / ties 1 / BF 2, 43.0 s, регрессии на base-pass "
     "`word_sorting-0` (192 → fail, 96 токенов) и `web_of_lies-0` (485 → fail, 500). Значит критерий обязан включать измеренный harm на base-pass кейсах."),
    ("Урок 140. Вред не специфичен к знаку — генерический сдвиг",
     "Sign-flip того же proposal (`b4a412b6…`, тот же Frobenius 0.010566) → адаптер `d7aa1e072ea1f075963c511f`, job `437d95a5…`: reject, losses **2**, "
     "те же два кейса (ws0 fail при 55 токенах, wol0 fail при 500), 44.6 s против 43.0 s у прямой полярности ⇒ обе полярности ломают base-pass одинаково; "
     "вмешательство в `blk.23.attn_output.weight` даёт генерический сдвиг, а не направленный эффект."),
    ("Грабль: compose требует привязки тензора",
     "`build_projection_program(compose)` отклоняет fit-предложение с «was not compiled for blk.23.attn_output.weight», пока в JSON нет поля `tensor`; "
     "минимальная обратимая правка — записать копию proposal'а с `tensor` (`b7e73f6e-l23-bound.json`, `negate-b7e73f6e-l23-bound.json`)."),
]
with io.open('docs/QWEN-LESSONS.md', 'a', encoding='utf-8') as f:
    for title, body in blocks:
        f.write(NL + NL + '## ' + title + NL + body + NL)

with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write(NL + '- Полный конвейер отработан (fit → bound tensor → compose → pack → quick_eval): `c0cff4dd…` и sign-flip `d7aa1e07…` оба reject с losses 2 ⇒ '
            'метрика величины недостаточна, нужен измеренный harm-контроль на base-pass кейсах.\n')
print('ok')