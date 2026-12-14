import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 307: L19-контраст отклонён валидацией — resident engine captures только L23
- Попытка case-native wol-пар на **blk.19.attn_output.weight** (наивысшая каузальная
  чувствительность 0.299 vs 0.128 у L23) не прошла: make_direction отверг tensor для
  не-captured слоя (нужен allow_any_layer/prepare_engine → рестарт, запрещён protocol'ом
  окна); probe_activations на L19 также не даёт usable ids для direction безcaptured engine.
- Вывод: все десять точек закрытия класса (урок 306) остаются на L23; смена слоя — путь
  вне текущего protocol (требует рестарта), зафиксирован как открытое направление,
  но не выполним без действия за пределами окна.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 307')