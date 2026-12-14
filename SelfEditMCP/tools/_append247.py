import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 247: ресёрч сведён в единую систему; fast-loop жив, tie-артефакт подтверждён
- docs/UNIFIED-SYSTEM.md: все ресёрчи (этот окно: arXiv 2511.18284 magnitude≠effect,
  ACL 2025 steering generalization poor, 2611.06001 CAA capability frontier,
  2603.18329 фиксированный α на held-out, 2605.07990 tool-calling linearly readable)
  + уроки 1–246 сведены в один конвейер с ценами стадий.
- Все 21 завершённый триал прочитаны (trial_result + result.json): 0 wins; 11 failed
  (both_failed 3–6), 10 invalid на preflight-гейтах (harm/exhaustive/branch-exhausted/
  trunk mismatch). Базовые ноги давали правильные ответы там, где вердикт fail.
- Живой fast-loop (pid 16948): l19-gentle на screen-word_sorting-0 = 1.12 c; delta
  одинаково −0.70/−0.72 на «2» и «3» ⇒ правка сдвигает обе метки (generic shift),
  а base margin между ними 0.18 — внутри шума ⇒ кейс вообще tie-артефакт.
- Следствие: скринить нужно на кейсах с ЯРКИМ линейным выбором (операция/ответ),
  а не на ties; путь «выбор операции» (182) — приоритет из 2605.07990 + LOGIC-FORK.
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended, total lines:', len(io.open(p, encoding='utf-8').read().splitlines()))