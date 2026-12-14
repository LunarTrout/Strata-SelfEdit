from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 66: что нужно для LDA/AffineGaussian и где это взять (2026-12-13)

Замер архива (`tools/scan-capture-verdicts.py`): 530 projection-каталогов, из них **121 с per-layer `base.L*.before.f32`** (61+60), 101 с decode before/input, только **6 с result.json** (метаданные adapter/engine/prompt, без вердиктов). Значит помеченных пар «активация + вердикт» в архиве нет.

**Что требуется для LDA/AffineGaussian:** активации двух классов на одном слое с метками correct/incorrect (или verbose/concise) — минимум 50 на класс (κ-floor, часть 57).

**Доступные пути получения:**
1. Trial-based с captures: `fork_workspace_trial` поддерживает input.capture_checkpoints → можно получить активации на реальных кейсах с вердиктами (требует workspace-кейсов и движка).
2. `capture_decode` / `scan_layers` — сейчас недоступны (0-byte логи).
3. Публичные датасеты пар (conciseness_verbosity_contrast) дают тексты, но не активации; нужны prefill-проходы через движок.

**Вывод:** следующий конкретный шаг — снять 50 помеченных пар через trial-путь с captures; до этого LDA/AffineGaussian-формы нельзя построить честно, а MeanDiff-форма остаётся в шумовой зоне (floor 0.04–0.34).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))