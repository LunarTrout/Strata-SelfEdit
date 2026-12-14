from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 29: аналитический критерий выбора слоя (WilKE/CAKE/O-Edit) (2026-12-13)

Источники: WilKE (2024.findings-acl.207): `l* = argmin_l δ_l / (‖W_l^proj‖₂ · σ(x·W_l^fc)²)` — нормировка по норме проекции и по активации слоя; CAKE (2026.acl-long.918) Locate-Weight-Assign Edit (LWAE): слои critical-region гетерогенны, uniform residual distribution плохо; O-Edit (2410.11469): ортогонализация directions даёт тысячи правок с 4.2× лучшим средним результатом; OrthoEdit: Progressive Null Space Projection обновляет базис по одной привязке за раз (без огромной конкатенации); MDM-OC: ⟨Δᵢ⊥, Δⱼ⊥⟩ = 0 через Gram-Schmidt для обратимой композиции.

**Перенос на нас:**
1. Выбор слота becomes вычислимый: нормируем наш контрастный вектор на ‖W_slot‖ (мы можем мерить `measure_weight_slice` rms — например blk.23.attn_output rms 0.0294) и на активацию входа σ(x) из captures → получаем **дозу в единицах слоя**, а не «α по вердикту».
2. Композиция: для multi-slot адаптеров применять Gram-Schmidt/OrthoEdit-проекцию вместо сложения → устраняет наши harm-композиты (subspace collisions).
3. Ограничение: критерий отбирает слои по способности принять правку, но не по causal-необходимости → надо совмещать с TE/PDE и replay-flip.

**Итог:** три независимых фильтра слоя: (a) доступность концепта (LAP), (b) чувствительность (attribution-patch KL), (c) приём capacity (WilKE-норма). Кандидат проходит все три до полного trial.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))