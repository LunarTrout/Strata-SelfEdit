from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 57: наш замер κ и noise floor на реальных captures (2026-12-13)

Скрипт `tools/compute-kappa2.py`: **2503** пар before/after f32 в `trials/projection/*/output/`, d=2048. Топ по ρ = ‖diff‖/σ: `patch_q23` base 8.72, diff 18.49, σ 0.193 → **ρ≈95.9**; `01-patch` ρ≈65.2; `blocked.l3`/`source.l3` ρ≈64.3; `patch_q15` ρ≈31.3; sham-ноги ρ≈18.6–22.1.

**Применение формулы** `E[cos] ≈ 1/(1+4/κ)`, `κ = nρ²/d`:
- при **n=1** и ρ=65: κ = 65²/2048 ≈ 2.06 → floor ≈ **0.34**;
- при n=2, ρ=65: κ≈4.1 → floor ≈ 0.55;
- при **n=50**, ρ=65: κ≈103 → floor ≈ **0.96**;
- sham-ноги (ρ≈19): n=1 → κ≈0.18 → floor ≈ 0.04.

**Вывод:** наши прежние сравнения направлений и «согласие» между прогонами имели floor 0.04–0.55 — то есть почти любой наблюдаемый cosine был в зоне шума. Чтобы floor вышел выше 0.9, нужно **n ≥ 50 пар** на класс (совпадает с plateau ToA-Steer N=50 и DenseSteer N=50). Значит следующий шаг: собрать 50 контрастных пар из реальных выводов trials и только после этого делать direction fit; до того любые cosine-артефакты неreported как evidence.

**Артефакты:** `tools/compute-kappa2.py`, `tools/headroom-cells.py`, `tools/cost-per-correct.py` (baseline 16 431 токенов/pass), `tools/scan-length-pairs.py` (243 trials с ≥3× разбросом).
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))