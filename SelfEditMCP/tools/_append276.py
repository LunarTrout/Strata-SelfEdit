import io
p = r'C:\Users\epicc\Desktop\StrataPortable\SelfEditMCP\docs\QWEN-LESSONS.md'
entry = """

### Урок 276: capture_checkpoints=true не дал чекпоинтов — hidden states недоступны
- Триал **a33e9954**: `trajectory_checkpoints` вернул `checkpoints: []` при `capture_checkpoints: true`
  и proof из 8 записей «off» ⇒ артефактов скрытых состояний по шагам нет, хотя события
  (list_dir/read_file/write_file/run_shell ×3) видны полностью.
- Следствие: grounded finalization-direction (урок 275: нужен сдвиг к записи solution.txt)
  нельзя построить из этого триала — нечего контрастировать; путь через workspace-captures
  закрыт тем же blocker'ом, что и fork parent-гейт (уроки 237, 255–256).
- Единственный работающий источник direction остаётся prefill/decode-снапшоты resident
  движка (399d5b2f shift 1.11 отклонён скрином; decode-contrast 0.263 суб-порогов, урок 274).
- Веса редактора не менялись; improvement не заявлен.
"""
with io.open(p, 'a', encoding='utf-8') as f:
    f.write(entry)
print('appended 276')