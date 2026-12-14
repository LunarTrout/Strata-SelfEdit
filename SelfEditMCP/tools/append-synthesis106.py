from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 106: гейт отклонил повтор diagnostic-ветки — новый адаптер вместо обхода (2026-12-13)

`0603b6732c53202fc396a815` (адаптер `005a14e1…`, состав 27+35) вернул **status=invalid**, `error="Diagnostic branch exhausted. Use verified local evidence for transfer or change intervention."`, stage `research_preflight`, 0 пар → ветка исчерпана (как и `984491d7`). Лимит не обходился переименованием/повтором того же адаптера.

**Действие в той же цели:** создан **новый** адаптер `06338c84b98fad52b255d2ca` — один компонент `blk.27.attn_output.weight`, rank 1, **scale 0.5** (другая доза), hypothesis + observable prediction записаны; отправлена пара на том же свежем bundle (`baseline_id d55595cb…`): **`4d2eb1fe85c5bf605f99f0cc`**, wait_seconds 0. Оракул/критерии не менялись; результат заранее не заявляется.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))