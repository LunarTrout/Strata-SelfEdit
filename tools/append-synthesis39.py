from pathlib import Path

p = Path('docs/SELFEDIT-EXPERIENCE.md')
text = """

## Синтез, часть 39: latent-to-language transition gap — теоретическое объяснение наших GDN-нулей (2026-12-13)

Источник: Huang et al. «When Steering Fails in Latent Reasoning» (2609.21662).

**Факты:** steering непрерывных (latent) thoughts даёт **существенно более слабый** эффект на последующую language generation, чем steering явного CoT, **даже при сопоставимых перемещениях скрытых Representations**; task information остаётся identifiable в latent space; выходное распределение меняется **резко на transition boundary**; task-related directions дают much weaker bidirectional control в latent CoT. Вывод авторов: **transition interface — центральный target** для designs latent-steering.

**Перенос:** наши 30 GDN-слоёв — это latent-канал; правки там двигают состояние, но не transfer'ятся в генерацию → flat ожидаем теоретически, а не эмпирически. Значит boost-кандидаты должны стоять **на стороне language generation** (QSA/attn_output слоты 3–39, приоритет 23/27 по VerifySteer-аналогу layer 22/36).

**Практический тест:** сравнить effect size правки на qsa_output против ssm_out при одинаковой дозе r; если ssm правка даёт ~0 margin change при большом weight shift — подтверждён gap, и слот закрывается.
"""
p.write_text(p.read_text(encoding='utf-8') + text, encoding='utf-8')
print('appended', len(text))