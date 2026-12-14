from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 16: что у нас реально есть для compression-пар (замер архива, 2026-12-13)

Скрипт `tools/scan-length-pairs.py`: **243 trials** имеют разброс длины вывода ≥3× между ногами, но короткие ноги почти всегда 2–11 символов («Done», отказ/truncation) — это не «concise reasoning», а пустые/обрывочные ответы. Примеры: `752a9cb6` ratio 1024 (2 vs 2048), `16c5e809` 619 (3 vs 1859), `c21a5cd2` 254 (8 vs 2034).

**Вывод:** ASC-requires пары «verbose и concise для одного и того же prompt», где concise — полноценный короткий reasoning. В нашем архиве таких пар нет, потому что все прогоны при одном режиме (max thinking). Значит нужно снять **новые прогоны при low и xhigh на одинаковых prompts из bench** (реальные промпты, не синтетика) — это 50 пар и даёт legitimacy источнику. Пока их нет, compression-класс остаётся приоритетом по литературе, но не доступным эффектом.

**Проверка доступности:** у legs есть `pi_session` jsonl-пути → prompt восстанавливается из сессии; поэтому пары можно строить по (prompt, content) без изменения оракулов.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))