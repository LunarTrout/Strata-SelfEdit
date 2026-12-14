from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 51: каузальное доказательство на идентичной архитектуре (LinearQuery, Qwen3.5-0.8B) (2026-12-13)

Источник: yuang-chen/LinearQuery (24 слоя, attention на 3,7,11,15,19,23; float32; recovery = (D_patched − D_corrupt)/(D_clean − D_corrupt)).

**Ключевые числа:**
1. **GDN recurrent state не несёт ответа:** перенос clean state **всех 18 GDN слоёв** сразу даёт recovery **+0.021 ± 0.002**; state reference остаётся ≈0.02 во всех восьми условиях stability → правки в ssm/state-канале физически не могут менять retrieval. Это каузальное подтверждение split-prefill и объяснение всех наших GDN-нулей.
2. **GDN layer 0 output @ source value token:** sufficient и necessary, **+1.043** в обе стороны; patch raw embedding даёт +1.066, весь layer-0 residual +1.067 → GDN-0 покрывает ~98% «re-insert the token». Layer 0 — это **learned second embedding**: token-identity re-encoder (affine R² = 0.921), conv/recurrence можно уничтожить за <65% PPL против 2200× при удалении выхода; zeroing других ранних GDN слоёв стоит <30% PPL.
3. **Readers:** softmax heads **L15H5 (+0.388)** и **L19H1 (+0.370)** читают через **V payload at source position**; K@source ≈0, Q@final ≈0; attention probability final→source почти не меняется (0.78→0.82) → writer меняет **что сохранено**, а не **куда смотрят**. L15H3/L23H3 несут эффект с противоположным знаком.
4. **Методологическая ловушка, которую они поймали:** surrogate table без покрытия chat-токенов давал accuracy 0.000 (артефакт) — coverage должен asserted'роваться. Аналог для нас: оракул/грейдер должен покрывать фактические токены кейса, иначе «fail» артефактен.

**Перенос на нас:** content-правки только на QSA слотах и целью должен быть V-payload путь (attn_output), а не recurrence; GDN слоты закрываются для content-класса. Our ранние правки L5/L13 = ровно тот канал, который каузально пуст.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))