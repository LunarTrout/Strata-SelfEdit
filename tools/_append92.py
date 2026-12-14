import io

NL = chr(10)
add = (NL + NL + '## Приращение: измеренная карта каналов (окно 67–91)' + NL +
       '- Бюджет кейса — конфаундер: base на word_sorting-0 даёт «2» ok при max_tokens 700 и «3» fail при 4096 (Уроки 67, 68).' + NL +
       '- Повторных независимых сэмплов на идентичном входе нет: кэш по case_key; дубликат submit_trial отклонён (70, 71).' + NL +
       '- Promotion-нога перегенерирует base-ноги (generated 5 / reused 0 против baseline 1/4) ⇒ вердикты сравнивать только внутри одного триала (83).' + NL +
       '- Preflight: legacy rank-1 → "Expansive projector"; повторный тот же proposal → "Diagnostic branch exhausted"; harm-адаптер → "Change mechanism, not dose" (72, 84).' + NL +
       '- Формат-гейт решён: build_projection_program + pack_factored_adapter принимает скомпилованный proposal (5ffcb239), но эффект того же proposal нейтрален (wins 0 / ties 2 / BF 3).' + NL +
       '- Пер-site порог: sham l2 от 9.2e-05 (L1) до 5.8334 (L29); donor-эффект на L4 = 11.8× drift scale, на L23 = 1.27× (87, 91).' + NL +
       '- Fit-путь структурно закрыт: input-строки не захватываются ("No such artifact ... input.f32") для fit и analyze_projection_weights (88).' + NL +
       '- answer_margin работает за секунды, но шум ≥ ~1.2 логита на идентичном входе (89, 90); ratio-гейт consistency-ratio.py отвергает оба измеренных класса до прогонов (75–78).' + NL)
with io.open('docs/CAUSAL-PILOT-SYSTEM.md', 'a', encoding='utf-8') as f:
    f.write(add)
print('ok')