import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 299: projection_diagnostic снова не завершился — fast-loop остаётся рабочим путём
- Ран **2996bad81e0a4434ac21e87c48932154** (c50c90fe на multistep-префиксе 643 токена,
  L23 position len−2) через несколько проверок `run_status`: done=false, log_bytes=0 ⇒
  тот же паттерн зависания, что у ранов 399d5b2f/6b0a24c2; вердикта base/patch/base нет.
- Вывод: projection_diagnostic ненадёжен в этой сессии;测量的路径 — fast-loop с
  proposal JSON и явным --chunk (уроки 289/294: чувствительность подтверждена, шум
  снижен в ~3× при chunk 4096).
- Шесть точек дифференциала (уроки 292–298) подтверждают закрытие класса direction-правок;
  counted-триалы не отправлены, ресурсы не потрачены зря.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 299')