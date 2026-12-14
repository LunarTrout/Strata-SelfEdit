import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 291: flip-знак scale-5 — восходящий generic shift, не gold-дифференция
- Тот же адаптер **f31183d0** × scale 5 с **flip-знаком** left (alpha<0 усиливает направление)
  на dyck-gap против random той же нормы × 2 (tools/_screen_scale5_flip.py, артефакт
  trials/evolution/scale5-flip-screen.json):
  - real «11»: +0.327 / +0.630; «no»: +0.488 / +0.620 (KL ≤0.001, cos ≥0.99999)
  - random «11»: −0.038 / +0.317; «no»: −0.045 / +0.096
  ⇒ величина и знак стабильны между прогонами и кратно больше random (первый отделимый
  по magnitude эффект в окне), но **оба таргета растут вместе** — upward generic shift,
  не сдвиг к gold '11' против альтернативы ⇒ counted-триал не отправлен.
- Вывод: sign-flip меняет направление сдвига (вниз → вверх), но не создаёт
  gold-дифференции; правило урока 250 (двигать gold ПРОТИВ альтернативы) по-прежнему не
  выполнено ни на одном из проверенных direction (уроки 259/282–290).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 291')