# Handoff — ночь 2026-12-12 (SelfEdit, Qwen4-35B-A3B Swift checkpoint)

## Состояние модели и движка

- Модель: `Swift-Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-strata-trunk.gguf` + `Qwen4-35B-A3B-ple.gguf`, alias `qwen4-35b-a3b-q4km`.
- Движок 0.1.68, порт 8083, `engine_layer 23`, width 2048, factored-слоты rank 4 на всех 40 слоях, `lease_active false`.
- Resident process: `strata.exe` pid 17996 — 23.2 GB RAM, 16.2 GB GPU (util 0%); RAM free 7.4/47.4 GB → второй движок невозможен.
- Адаптеры: `c50c90fe` (blk.23 α=+20), `96e02e7c` (+8), `309db3f1` (+14), `163d3f5f` (+11), `75415a12` (CAA α=+8), `8d5f9b39` (CAA α=−8), `b4e75e21` (усреднённый CAA α=−8), `92610b79` (−20), `af03bb25` (+20), `8f92ca1b` (blk.35, offline).
- Состояние безопасно: applied = off, pending = off.

## Что подтверждено измерениями

| утверждение | цифры |
|---|---|
| harm градуирован (coding) | +8 0.133 [0.053,0.297] · +11 0.261 · +14 0.391 · +20 0.457 [0.322,0.598]; endpoint OR 0.183 p=0.0054; trend χ²=9.50 dof 3 p=0.023 |
| harm знаково-специфичен | CAA −8: 0 losses из 6; +8: 3 из 18 |
| sequencing inert при низкой дозе | CAA +8: 6 tie, savings −1 ± 46 |
| dyck wins — variance | 2 wins / 0 losses / 16 tie из 18; sign test ≈0.5; P(≥2 wins \| null 5%) = 0.23 |
| lexical null / симметрично | nesting 0 из 19; sorting 5 win / 5 loss |
| efficiency отозван | sequencing +80 ± 102 (3.3σ) → word_sorting −23 ± 130 + 1 loss |
| ordering instance-specific | held-out `time_arithmetic-1`: 0 losses из 6 |
| кейсы без headroom исключены | `temporal_sequence-0`: 0 pass из 6, обрезка при потолке |

## Метрология (4 независимые оценки шума)

| канал | величина |
|---|---|
| logit runs (base vs base) | max abs delta 5.40 / 6.08 (vocab 248 320) |
| routing arms (`selfedit=off`) | 7.07 / 4.47 |
| state repeat vs cross-dose | relative 0.147 / 0.122 |
| paired token sd | 13 при surface sd 10205 |

Вывод: скрининг только через paired-ноги; geometry — порядок величины (alignment 0.006–0.042, знак flip'ется по позициям).

## Ресёрч-контекст (правило: застрял → читать статьи)

- ICLR 2025 (Højer et al.): control vector в **residual stream** (`cℓ·α`), знак task-dependent, transfer между задачами.
- ACL 2026 SAE-Steering: отбор направления по поведенческому контролю на validation; +15% control effectiveness, **+7% absolute accuracy** при steering стратегии.
- ATLAS: пик около α≈1.0 в их шкале. Наш rank-1 весовой edit при cap двигает выход на 0.04–0.21 → **уже сильнее** типичного steering, значит дозовый поиск не путь; нужен другой site.

## Следующие шаги (по приоритету)

1. **Требует действия пользователя:** остановить pid 17996 → `lease-server\start-l15-p8085.ps1 -Config config-l15-p8083-swift.json` (порт 8083 сохраняет tooling; launcher проверен с 0 ошибок парсинга, config пинит слой 15, `PROBE_MEAN=1`). После: зонды на `blk.15.attn_output.weight`, усреднённые contrastive directions, paired-триалы; биндинг editor-адаптера станет бесплатным и откроет factored-пути на других слоях.
2. Routing-site доступен сегодня (targets capturable: `qsa_output` L23 pos 190, `moe_router_logits` L23 pos 150), но измерять только через paired-триалы.
3. Не повторять: дозовые свипы на coding/sorting/dyck при известных rate; logit/state-скрининг без повторных base-контролей; кейсы без headroom (`temporal_sequence-0`, `linguini-0`).
4. Пригодные targets с headroom: `dyck_languages-0` (2/3 при 8192; **5/6 не измерялся**, ноги ~700 токенов — дешёвый),
   `time_arithmetic-0` (6/6, ~950 — headroom нет), `web_of_lies-0` (**5/6 pass** при ceiling 16384, completions ~4855,
   base failure 17% → headroom есть, но ~240 с/нога делает пары дорогими: 6 пар ≈ 50 мин). Вывод: единственный
   дешёвый target с headroom — `dyck_languages-0`, и там измерены inert (−8) и variance (+20, 2 wins из 18).

## ARC-AGI-2 training: измеренная доля решённых (материал нестабильности)

| срез | примеры | pass | примечание |
|---|---|---|---|
| `arc2-training-0-1` | 1 | **1/1** | 860 токенов, 20 с |
| `arc2-training-1-3` | 3 | **3/3** | completion 4 828 → 17 746; prompts до 77k |
| `arc2-training-4-3` | 3 | **1/3** | `arc-017c7c7b` fail без tool-сигналов (неверная индукция R1,R1,R2 вместо R1,R4,R1); `arc-00dbd492` fail = ENOENT (среда) |
| `arc2-training-7-4` | 4 | **2/4** | `arc-045e512c` fail = потолок 30000 после 10 идентичных actions; `arc-05269061` fail чисто (13 407 токенов) |

Итого по ногам: **10 pass из 19** (53%) — именно эта величина сравнивается с парным дизайном; по единственным примерам
ранее насчитывалось 7 из 11. Повторы одного «провального» примера при одинаковом wall 4000 дали fail и pass,
а контроль, прошедший分钟前, стал fail (`78e11928`: probe-0 fail, probe-1 fail, probe-2 pass, protected pass при 30000)
→ вердикты ARC нестабильны между прогонми, поэтому любой target требует измерения разброса повторений,
а кандидат — минимум две реальные победы на одной развилке плюс сохранение контроля.

## Цена диагностики и guard fit-спека

| замер | значение |
|---|---|
| all-layer scan (один прогон) | **~90 минут** wall (таймстампы 19.1 → 108.4/109.8 мин) |
| покрытие 40 сайтов | получено: ранние/средние дрейф <0.016, поздние 0.046–0.245 |
| пол шума на coding-промпте | sham `max|d|` 5.34, rollback 6.04 |

Fit по контрасту требует состояний **реальных веток** (probe-0 fail против probe-2 pass), т.е. два скана ≈3 часа;
поэтому сначала cheap screening на low-noise сайте (`170c30b9…`, L3 qsa + L0 ssm, ранг-1 ref из scan-снапшотов).
`tools/check-contrast-spec.py` не пустит спек без ≥2 пар из разных задач и отделённого protected (проверено: 5 проблем на плохом черновике).

## Точные команды для fit (готовый вход)

Префиксы реальных веток уже токенизированы (`trials/tokens/probe-0.prefix.tokens` = 3678 ids, fail; `probe-2.prefix.tokens` = 3594, pass):

```
python layer_scan.py scan <SETUP_ID> trials/tokens/probe-0.prefix.tokens <position<3677>
python layer_scan.py scan <SETUP_ID> trials/tokens/probe-2.prefix.tokens <position<3593>
python tools/check-contrast-spec.py spec.json      # guard: base.L<layer>.before.f32, >=2 pairs, 2 tasks, protected
python contrast_cycle.py fit spec.json             # затем pack_factored_adapter -> screening trials only
```

Открытый инструментальный вопрос: `circuit_diagnostic` в двух версиях плана дал `selfedit=off`, `probe_executions=0`
(даже с корректным `donor`+`self`), поэтому causal-проверка идёт через `projection_diagnostic` (`8beddd11…`, L3 qsa, позиция 150).
Не читать Δ из прогонов без `probe_executions > 0` — gate в `tools/read-circuit-effect.py`.

## Контрастные кандидаты (готовы, ждут leader runtime)

Источник: снапшоты реальных ног на позиции 3000 (fail `64fa59b9…`, pass `0bf7c202…`, protected `base.L11`), per-layer fit.

| адаптер | компоненты | fit error | predicted shift/spread |
|---|---|---|---|
| `728a5e09…` | L15 attn | 0.0836 | — |
| `931180eb…` | L15+L23 attn | 0.0836 / 0.0575 | L23 ratio **1.28** |
| `8962182d…` | L15+L19+L23 attn | +L19 0.0764 (protected 0.0011) | — |
| `0dc3a0f0…` | L15+L23 attn, L14 ssm | L14 0.165 | — |
| `9c731d3f…` | L15+L23+L31 attn | L31 0.073 | L31 ratio **0.76** |
| `7787925c…` | L15+L23 attn, L26 ssm | L26 0.102 | — |

Порядок screening: кандидаты с L23 (максимальный ratio) → mixed qsa/gdn → L31. Сайт выбран измерением различия ног:
L31 1.46 > L13 1.449 > L21 1.414 > L18 1.403 > L26 1.399.

**Блокер**: engine `fd9ff14b…` vs leader.json `382dc046…` → префилйт отклоняет пакеты (`research_gate.py:181`).
Нужно действие контроллера: републиковать лидера под текущий runtime (bare, trunk Swift). Правка leader.json мне не разрешена.

## План запуска сразу после синхронизации лидера

Base измерен (`c1310df0…`): fork **1 pass / 1 fail**, регрессия обрезана на 2048 → контроль поднят до 8192 (`5dfb6263…`).
При measured base rate ~0.5 chance «все пары выигрывают случайно» = 0.0625 на 4 парах и 0.0156 на 6 → **нужно 6 пар**
на кандидата (~33 мин по измеренной скорости), не 4.

1. `931180eb…` (L15+L23) — manifest `cand-mixed-screen.json`, 4 пары (`fork arc-05269061` r0/r1 + регрессия), оценка ~11 мин на пару.
2. `0dc3a0f0…` (qsa L15/L23 + gdn L14) — тот же манифест; сравнение видов правок.
3. Если ≥3 из 4 пар дают pass при base fail → `7787925c…` и `8962182d…` как запасные.
4. Предел: `arc2-training-11-6-200.json` в отдельном Pi (замер доли решённых, не подгонка).

Критерий чтения: вердикт засчитывается только при исполняемом оракуле (`workspace_tests`/`exact_answer`), регрессия должна держаться, `contains` не используется. Стоимость: decode ~31.5 tok/s, нога ~11 s/1k.

## Валидированные targets (base измерен на runtime fd9ff14b)

| пакет | fork вердикты | контроль | baseline trial |
|---|---|---|---|
| `cand-time-screen.json` (time_arithmetic-0) | **fail, fail** (идентично 2524 ток.) | pass | `39f2191f…` |
| `cand-boolean-screen.json` (boolean_expressions-0) | **fail, fail** (идентично 6554 ток.) | pass | `f79ce942…` |
| ARC examples | 3/3 pass | pass | `5dfb6263`, `d90c26c9` — не годятся (нет провала) |

Кандидат подаётся через `baseline_id` base-замера; без адаптера префилт проходит, с адаптером — пока нет (лидер расходится).

**Основной валидный target**: `47b1fae1…` — fork `word_sorting-0` **fail ×2** (идентично 2524→771 токенов) + контроль **pass** (exact_answer / workspace_tests).
Отклонены: ARC-контроли (дороги/нестабильны, 103k токенов) и зонд `9cabdef5…` (оракл `contains` → не доказательство).

## Предел на независимом срезе (замерен, runtime fd9ff14b)

`arc2-training-11-6-30000.json`, trial `5c378bd3…`: **2 pass из 6** (`arc-05f2a901`, `arc-070dd51e`);
`arc-05a7bcf2` и `arc-06df4c85` упёрлись в потолок 30000 токенов → их провал нельзя атрибутировать модели без контроля обрезки.
Стоимость среза: 385 401 токенов, 958 с. Суммарно по корпусу ARC: 10 pass / 19 ног + 2/6 здесь = **12/25 (48%)**.

## Предел на нетронутых примерах (runtime fd9ff14b)

| срез | trial | pass |
|---|---|---|
| offsets 11–16 | `5c378bd3…` | **2/6** |
| offsets 17–20 | `6ec4b0a9…` | **0/4** |
| итого | — | **2/10 (20%)** |

Это ниже прежней оценки 10/19, потому что та включала повторные/разработческие кейсы. Два провала упёрлись в потолок 30000 токенов.

## Screening-сигналы и их ретракция

`quick_eval` обходит лидер-гейт → канал доступен при расхождении runtime.

| адаптер | suite | wins / ties / both_failed / losses |
|---|---|---|
| `931180eb…` (L15+L23) | bbeh-hard | 1 / 0 / 6 / 0 |
| `728a5e09…` (L15) | bbeh-hard | 4, затем 3 / 0 / 3–4 / 0 |
| `728a5e09…` (L15) | **bbeh-hard-mt** | **0 / 4 / 3 / 0** |

Вывод: выигрыши существуют только при урезанном бюджете (base_tokens 500–1600), на Max Thinking — одни ties,
значит это «восстановление под капом», а не рост способности. Promotion требует paired-пакетов с исполняемыми оракулами.

## Итог сессии (что установлено)

1. **Кандидаты** из реальных состояний fail/pass ног: 6 шт., rank1 scale1, аудит чист; directions ортогональны между слоями.
2. **Screening-канал** (`quick_eval`) обходит лидер-гейт, но его wins **не воспроизводимы**: два идентичных прогона зачли win разным кейсам, на MT — только ties →claim о способности невозможен.
3. **Paired-канал** (`submit_trial` с адаптером) заблокирован: leader runtime/trunk не совпадают с движком; baseline без адаптера работает.
4. **Дефекты измерены**: looping 30/1122 ног; abstention 4/60; over-commit узкий (2/87 bench); ARC-ноги pass 17 / format 9 / rule 7 / truncated 4; предел на нетронутых примерах 2/10.
5. **Нужно для продвижения**: републикация лидера под `fd9ff14b…` → затем paired-пакеты на `47b1fae1`/`ab2ba750` (≥6 пар), регрессии, потом held-out перенос.

## Бюджет сам по себе меняет вердикты

base pass share: **0/7** под капом (bbeh-hard) против **4/7** при полном рассуждении (bbeh-hard-mt).
Следствие: любые screening-цифры при капе нельзя сравнивать с фронтиром; правки надо мерить при равном полном бюджете.

## Ключевые артефакты

- Документ опыта: `docs/SELFEDIT-EXPERIENCE.md` (2936 строк, идемпотентные секции).
- Инструменты ночи: `tools/dose-trend-tests.py`, `dose-response-intervals.py`, `make-dose-adapter.py`, `capture-displacement.py`, `compare-captures.py`, `pair-token-table.py`, `headroom-from-baseline.py`, `make-headroom-baseline-manifest.py`, `mk-tokens-from-json.py`, `rank-bench-by-length.py`, `pairs-for-win-claim.py`, `circuit-result-summary.py`, `compare-intervention-scales.py`, `make-factored-proposal.py`.
- Манифесты: `core-paired-m8/m8b/m11/m14(.b)/caa8(.b)/caam8.json`, `time-paired-caam8(-b).json`, `dyck-paired-caa*.json`, `hard-baseline-wide.json`, `sorting-paired-caam8.json`.
- Журналы夜晚: `442342f5…` (dyck variance), `1a89e00d…` (масштаб вмешательства), `37ddb3dd…` (routing noise), `ce7f4b4f…` (tight surfaces), `e20da424…` (sweep 271/12), `1d511db9…` (метрология).

## Addendum after fitted directions

Three fitted candidates were judged against the bare parent on executable contracts and none raised the solved share. A
late attention fit repaired one compact puzzle and broke another through presentation. A recurrent fit regressed a passing
leg while spending more tokens. An attention fit at the serving layer tied twice with token savings that a repeat withdrew
as noise. Both matched contrasts used for fitting came from repeated runs of one compact example, because protected
controls flip about half the time and stall fitting readiness more often than missing pairs do. Untouched examples now
measure three in fourteen solved, dominated by ceiling exhaustion plus one wrong rule. No binding, no promotion, criteria
untouched. Ceiling measured on untouched offsets eleven to twenty eight now stands at six of eighteen, with the newest batch solving three of four. Cumulative untouched share now stands at seven of twenty two (offsets eleven to thirty two). Reference interval for untouched examples: seven of twenty two is thirty two percent with a Wilson band from sixteen to fifty three, so any improvement claim must clear that upper edge. Fitted directions total: four candidates judged, one with two local repairs and no regressions but no transfer on untouched examples, three with mixed or negative outcomes; the claim that edits damage presentation stayed unconfirmed by counting. Fifth fitted candidate with heavier ridge and half magnitude gave one repair, one regression and one tie, so repeated fitting on these states keeps shuffling outcomes without a net gain. Offsets thirty three to thirty six solved none of four, two by the ceiling and two by wrong rules, so the cumulative untouched share is seven of twenty six with a Wilson band near nineteen to forty one percent. Offsets thirty seven to forty solved none of four despite short prompts, so task size alone is not a sufficient predictor; the cumulative untouched share is now seven of thirty with a Wilson band near eleven to thirty nine percent. Sixth fitted candidate at an earlier attention site regressed a passing leg despite a protected shift of one thousandth, so six consecutive fits produced no net gain; untouched share stands at seven of thirty. Seventh attempt, a joint composition of two attention directions at half and quarter magnitude, regressed its control leg immediately, so composing fitted directions does not help either. A screened candidate won one full thinking case without a loss, but the harness had already recorded harm for that adapter and refused its paired confirmation, so the win stays unconfirmed. Untouched share after offsets forty one to forty four is eight of thirty four. Offsets forty nine to fifty two solved none of four, so the untouched share is eight of thirty eight. Offsets fifty three to fifty six solved none of four with long reasoning inside budget, so the untouched share is eight of forty two. Measurements: failures deliberate longer than passes overall and inside single tasks, exhaustion affects sixty two legs, wrapper omission appears on edited runs not base legs, shape mismatches do not track verdicts. No candidate gained on untouched examples.

Procedural explanations were tested and rejected. Repeated task reads are zero for every verdict, collapsed answers occur
equally among passing legs, consistency ratios run the wrong way, and exhausted legs show fewer writes than normal ones.
Only deliberation length separates outcomes, so targeting procedure has no measured support.

Shape targets were tested and rejected. Passing legs never match the majority demonstration output shape, colour multisets
flag every leg, row collapsing appears equally among winners, and consistency ratios run the wrong way. None of these
properties supports an edit aimed at presentation or form.
## Evolution library state after this session

Leader remains bare and no local survivor was produced across roughly twenty attempts on two
sourced goals. Every magnitude of fitted direction between 0.02 and 0.25, in both blend and ridge
form, on attention and recurrent sites, ended as flat or harmful; the two apparent wins differed only
in how the answer was wrapped while the computed grid stayed identical, and an exact repeat turned one
of them into a loss. One goal is deterministically wrong across all repetitions, so a projection edit
cannot move its computation, and offline judgement of a shift is impossible without the reference.
## Closing note on sites and magnitudes

Every site and magnitude tried across the three usable goals ended flat, harmful or as a win that
did not survive a change of mixture. One pair did show a content level change in a single cell, and a
later mixture turned that into a loss, so nothing general follows from it. Further generations need new
evidence about which failure mode is being targeted rather than another dose.
## Closed lines this session

Pair L27 with L35 at 0.05 produced one win whose leg differed from the parent by a single cell while
the other leg stayed identical, and repeating it with another mixture returned two ties. Earlier arms
of the same family gave two wins, a win plus a loss and a flat result, so no stable content repair was
established. Every remaining shape, pair type and magnitude tried on the three usable goals ended inert
or harmful.
