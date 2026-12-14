from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 13: TE vs PDE — почему наши «flat» мог быть компенсацией (2026-12-13)

Источники: Vaidyanathan et al. «The Curse of Multiple Mediators» (2606.27510); McGrath Hydra; Nanda «Explorations of Self-Repair»; Li «Node-by-Node White-Box Walkthrough» (Qwen3.5-0.8B Q4_K, 18 GDN + 6 attention); «Do Language Models Use Their Depth Efficiently?» (per-layer ‖h‖, ‖a‖, ‖ml‖ на Llama-3.1-70B).

1. **Три эффекта:** TE (B реагирует свободно), direct (B заморожен), mediation. Если downstream компенсирует, **direct большой, TE мал** → our правка выглядит flat именно так. Значит flat ≠ «нет влияния», а «влияние гасится» — и это измеримо: patch донора с свободной реакцией против freeze.
2. **Практический тест на нашей сети:** применять правку и мерить не только margin целевого токена, но и **изменение下游 logits** (TE) vs frozen-downstream (direct). Если direct ≫ TE, слой имеет гидру-компенсацию → кандидат не идёт в прогон; нужен layer с высоким TE при малой дозе.
3. **Depth-efficiency:** у эффективных моделей sublayer-вклады растут медленнее нормы → слои late имеют больший относительный вклад; ещё один аргумент за late full-attention target вместо наших L5/L13.
4. **White-box на Qwen3.5-0.8B** показывает точную decomposition attention output через `W_O` колонки per head → для нашей модели это путь к head-level правкам, если движок даст доступ к q/k/v/o; сейчас доступен только `attn_output`.

**Итог:** в измерительный контракт добавляем TE/PDE разделение и требование TE > noise floor контролей до любого полного прогона.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))