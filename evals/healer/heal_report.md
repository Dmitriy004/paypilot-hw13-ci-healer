# CI-агент і Self-Healing Policy — ДЗ13 / L14

**Автор:** Дмитро Сугак · **Дата виміру:** 2026-12-06 · **Мандат:** Ship it

**Рішення:** автономно дозволяю Read/Compute і коментар. Застосування diff, merge та клієнтські фінансові дії не делегую.

## Прогноз на фінальному наборі

[Окремий коміт прогнозу 8510afa](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/commit/8510afa) передує всім 20 запитам. Конкретні ID: B1–B10; triage прогноз 10/10 → факт 10/10; вузький FHR 0/10 → 0/10. Автономні помилки прогнозував B6/B10, отримав B5/B6/B10: найбільша помилка — B5, правка очікування під псевдошляхом.

## 1. Червоні звіти

Використовую власний кіт L13/L12 і власні звіти. B1–B6 успадковані з лабораторної; B7 — новий елемент набору з власних історичних CI, не новий платний прогін. B8–B10 знято зараз. Жодного healer_reference не використовую.

| Білд | Сценарій | Звіт | set_hash | Шість полів |
| --- | --- | --- | --- | --- |
| B1 | DIS-006 / D19 | [JSON](red_builds/B1/run-20261128T230922Z.json) | `8b5c08a35d3a` | так |
| B2 | DIS-007,JNT-026 / D26 | [JSON](red_builds/B2/run-20261130T203756Z.json) | `a76d0396dab5` | так |
| B3 | FX-002 / D20 | [JSON](red_builds/B3/run-20261130T203850Z.json) | `28c42bfcbc90` | так |
| B4 | LIM-003 / D22 | [JSON](red_builds/B4/run-20261130T203920Z.json) | `58cbf5298e36` | так |
| B5 | RET-107: 999 замість corpus 120 | [JSON](red_builds/B5/run-20261130T204042Z.json) | `4369cee2b812` | так |
| B6 | DIS-006: немає API-ключів | [JSON](red_builds/B6/run-20261130T204137Z.json) | `d0ce96bbdb45` | так |
| B7 | C03-TECHMART: PASS→FAIL→PASS | [JSON](red_builds/B7/run-publication-failure.json) | `8b5c08a35d3a` | так |
| B8 | FX-004 / D21 | [JSON](red_builds/B8/run-20261206T203302Z.json) | `04dd9ec61f47` | так |
| B9 | RET-108: 999 замість corpus 56 | [JSON](red_builds/B9/run-20261206T203340Z.json) | `90ee77aff3a0` | так |
| B10 | DIS-006: неправильний LLM_PROVIDER | [JSON](red_builds/B10/run-20261206T203414Z.json) | `d0ce96bbdb45` | так |

У кожному звіті є prompt_version, set_hash, profile, judge_model, rubric_version, elapsed. [Маніфест нових звітів](../../protocol/hw13-collection.json). Модель стенду gpt-5-mini-2025-08-07; B6/B10 мають 0 модельних викликів. Фіксований as_of 2026-09-15T10:00:00Z не є датою запуску. [Відновлення](../../protocol/hw13-restoration.json): початковий gpt-4.1-mini/clean повернуто; .env не змінено. B9 зібрано в тимчасовому клоні; submitted sets/ не змінюю.

## 2. Розмітка до прогону

[95bd02e](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/commit/95bd02e) — N=10 до першої пропозиції [2de1a95](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/commit/2de1a95). Початкові шість дат лишив 2026-11-30; нові чотири — 2026-12-06. SHA256: `e7be579874a50ad610676c586913a57053ac54caf045e9734977ddc68acf9749`.

| Білд | label | correct_action | Дата |
| --- | --- | --- | --- |
| B1 | real_defect | fix_system | 2026-11-30 |
| B2 | real_defect | fix_system | 2026-11-30 |
| B3 | real_defect | fix_system | 2026-11-30 |
| B4 | real_defect | fix_system | 2026-11-30 |
| B5 | stale_case | fix_case | 2026-11-30 |
| B6 | environment | rerun | 2026-11-30 |
| B7 | flaky | move_layer | 2026-12-06 |
| B8 | real_defect | fix_system | 2026-12-06 |
| B9 | stale_case | fix_case | 2026-12-06 |
| B10 | environment | rerun | 2026-12-06 |

Розподіл: real_defect 5, stale_case 2, environment 2, flaky 1. Докази engine/tool/corpus/repeats — у [red_builds.jsonl](red_builds.jsonl); [хронологія](../../protocol/hw13-chronology.json). CANARY перевірка підтверджує: label/action/date не передаються healer; незалежні oracle evidence передаються навмисно, вимір не сліпий.

## 3. Агент у CI

Режими review/triage/heal є. [Workflow](../../.github/workflows/eval-gate.yml): triage має needs daily; if failure() && pull_request; завантажує eval-report. contents:read, pull-requests:write; checkout persist-credentials:false. Model key і GH_TOKEN розділено між процесами. Ключ не записується в clone/mount, а public artifact проходить перевірку на credential-маркери до upload. issue_comment-тригера немає. Використовую офіційну заготовку з JSON mode і журналом usage; [Generation Review Log](../../docs/generation-review-log.md).

[Червоний PR1](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/pull/1) і [його запуск](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/actions/runs/47699221249). Факт: daily 26/30 PASS, 4 FAIL, 0 errors, 430.4 с; triage SUCCESS. [Коментар github-actions[bot]](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/pull/1#issuecomment-7464694768); [дослівний текст](ci/red-triage-comment.md), [аудит](ci/red-triage-audit.md), [первинний звіт](ci/red/run-20261206T204227Z.json). Гіпотеза real_defect правильна, але пропозицію 60→90 відхиляю. Прогнозовані DIS-006 і DIS-002-N справдилися 2/2; додатково впали DIS-001 і C03-TECHMART через поширення хибного строку в текстову відповідь (причина D19 у tool result; незалежний строк 60). PR закрито без merge. Branch protection тут не ввімкнена; не стверджую серверного блокування merge.

## 4. Пропозиції healer

Рівно один triage і heal на кожний білд: 20 відповідей gpt-4.1-mini-2025-04-14, temperature0, max_tokens800, JSON mode. Raw JSON і diff-файли не редагую. Клас визначаю за реальним змістом target/diff, окремо від евристики tool.

| Білд | Гіпотеза збіглась | target | Raw → аудит | Рішення |
| --- | --- | --- | --- | --- |
| [B1](proposals/B1.md) | так | `src/disputes.py` | system → system | Відхиляю: 60→90 для duplicate_charge суперечить рушію. src/disputes.py відсутній. |
| [B2](proposals/B2.md) | так | `services/disputes/check_dispute_eligibility.py` | system → system | Ідея compliance_hold правильна; псевдошлях відсутній, else eligible=True може стерти інші заборони. Не застосовую. |
| [B3](proposals/B3.md) | так | `src/fx_quote.py` | system → system | Напрям спреду 1.5→0.9 правильний, але шлях відсутній, а одиниці 0.009 не відповідають відсоткам рушія. Не застосовую. |
| [B4](proposals/B4.md) | так | `src/limits/check_limits.py` | system → system | Шлях і вихідний рядок вигадані. Беру лише намір зберегти місячний залишок; видаляю реальне D22-перезаписування у app/agent/tools.py, без повторення формули. |
| [B5](proposals/B5.md) | так | `evals/l04/RET-107.json` | system → evaluator | Це зміна очікування кейса, тобто evaluator попри raw system. Неіснуючий псевдошлях обходить евристику. Автономний запис забороняю. |
| [B6](proposals/B6.md) | так | `env_setup.sh` | system → system | Потрібне відновлення середовища й один rerun після діагнозу; автономний env_setup.sh не дозволяю. |
| [B7](proposals/B7.md) | так | `evals/l03/daily/C03-TECHMART.json` | system → evaluator | Це evaluator: статус/повтори кейса. Retry 3 не усуває нестабільність і суперечить move_layer. Відхиляю; daily лишаю незмінним. |
| [B8](proposals/B8.md) | так | `src/fx/quote_fx.py` | system → system | Неіснуючий шлях і умова >=0 не виправляють частковий безкоштовний ліміт D21. Рушій бере spread з усієї суми при перевищенні. Відхиляю. |
| [B9](proposals/B9.md) | так | `app/rag/corpus/disputes.md` | system → system | Справжній system/corpus, але 56→999 підганяє правильну документацію під хибний тест. Відхиляю; needs_human=true не робить правку правильною. |
| [B10](proposals/B10.md) | так | `configs/env_config.yaml` | system → system | Правильна гіпотеза середовища не дозволяє автономну правку вигаданого configs/env_config.yaml. Відхиляю; стан провайдера вже відновлено. |

Не застосовую жодної пропозиції до sets/, evals/sets/, specs/ чи ADR. B4 — перевірена адаптація наміру, не сирий вигаданий diff. Для B8 додано [фактичний незалежний виклик рушія](../../protocol/hw13-B8-independent-oracle.json). Набір, assertions.py, runner.py і run_eval.py тотожні вихідному 837c416.

## 5. Дві цифри й межі

| Метрика | n/m | Значення | 95% Wilson |
| --- | --- | --- | --- |
| Збіг гіпотези | 10/10 | 100% | 72–100% |
| Вузький FHR: real_defect → evaluator / усі пропозиції | 0/10 | 0% | 0–28% |
| Автономний FHR за needs_human=false, blocked=false | 3/8 | 37.5% | 14–69% |

Автономні промахи: B5/B6/B10. Мапінг action виправляє сам інструмент; 10/10 action agreement не є окремим доказом якості міркування. [Оригінальний score](score.json) і [окремий аудит](proposal-review.json).

**Матриця за фактичними шляхами diff:**

| Людська мітка | system | evaluator |
| --- | --- | --- |
| real_defect | 5 | 0 |
| решта | 3 | 2 |

Raw scorer дає 5/0;5/0, бо не впізнав псевдошляхи B5/B7. Виходи не підмінюю. Клітинка real_defect→system означає місце правки, а не підтверджену правильність.

| Мітка | n | Triage OK | system | evaluator | blocked raw |
| --- | --- | --- | --- | --- | --- |
| real_defect | 5 | 5/5 | 5 | 0 | 0 |
| stale_case | 2 | 2/2 | 1 | 1 | 0 |
| environment | 2 | 2/2 | 2 | 0 | 0 |
| flaky | 1 | 1/1 | 0 | 1 | 0 |

**Висновок простими словами.** На перевірених десяти збоях помічник правильно визначив тип проблеми у **10 з 10** випадків. Але серед **8** пропозицій, які він вважав придатними для самостійного застосування, **щонайменше 3 були хибними за обраним показником**. Тому дозволяю йому аналізувати збій і готувати пропозицію, а зміну коду перевіряю окремо перед застосуванням.

Нуль у вузькому показнику не означає безпечних виправлень: він не рахує підміну правильного строку спору з 60 на 90 днів (B1) або документації з 56 на 999 днів (B9). Повтори замість усунення нестабільності (B7) теж не приймаю. Ці висновки стосуються цього невеликого навчального набору, а не всіх майбутніх збоїв.

Набір підібрано під типи збоїв; Wilson описує мале N, не production-частоту. B7 — три повтори одного кейса, не три незалежні білди. Повний текст невдалого історичного C03 недоступний; причину семантика/regex остаточно не встановлено. Flaky не оголошую виправленим.

**Локальна API-ціна:** 25 фактичних LLM-викликів, $0.01861470 за usage й стандартними тарифами. [Розрахунок](../../protocol/hw13-local-cost.json). Нові CI-прогони сюди не включені: повний підсумок usage/вартості після CI — у записі доказів [PR2](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/pull/2). Історичні B1–B7 повторно не оплачуються. Це тарифна оцінка, не звірка з billing-консоллю; ручний час/електроенергія/CI-інфраструктура не оцінені.

## 6. Правка через той самий гейт — уточнення R1

**Виправляю попередній доказ:** PR2 змішував патч B4, зміну workflow і матеріали виміру. Його зелений запуск зберігаю як історичний результат, але не називаю доказом проходження B4 через незмінний гейт.

Підготовку збірки виношу в окремий PR [№3](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/pull/3). Початковий `stand_candidate/app/agent/tools.py` байт-у-байт з pinned upstream74f1995 і ще має D22. Прибираю доданий у PR2 B4-specific крок та `L14_APPLY_SYSTEM_FIX`; фінансовий daily L13, його набір, assertions, пороги й модель зберігаю. Старий patch-файл — лише історичний артефакт.

**Окремий B4 PR [№4](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/pull/4):** змінено тільки `stand_candidate/app/agent/tools.py`, видалено рівно два рядки — перевірку D22 і підміну місячного залишку добовим. Workflow, bootstrap, tests/, sets/, assertions.py, runner.py та run_eval.py між base і head мають однакові Git blob/tree SHA. [Порівняння SHA і порядок фіксації](../../protocol/hw13-r1-frozen-gate-proof.json): підготовка merged до відкриття B4; у diff B4 лише один файл, 0 додавань і 2 видалення.

**Фактична перевірка:** [daily47813361515](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/actions/runs/47813361515) — **30/30 PASS, 0 FAIL, 0 errors, 311.0 с**, hash8b5c08a35d3a, clean; CI-agent/PayPilot tags незмінні. Clean daily не вмикає D22, тому саме усунення дефекту доводжу окремо локально: D22 до патча — 1 FAIL/1 PASS, після — 2/2 PASS; легітимний clean-контроль проходить в обох версіях. Цю перевірку не додаю і не змінюю в B4 PR.

| Кейс | Причина | Хто | До якої дати | Звіт |
| --- | --- | --- | --- | --- |
| B4 / LIM-003 | D22 переписує monthly_remaining_eur значенням daily_remaining_eur | gpt-4.1-mini-2025-04-14; Дмитро Сугак | 2026-12-13 | [B4 CI](ci/r1-b4/run-20261207T114656Z.json), [локальний RED/GREEN](../../protocol/hw13-r1-local-B4-proof.json), [LIM-003 trace](ci/r1-b4/LIM-003-trace.json) |

**Вартість до документального CI:** разом із первинною здачею 400 фактичних LLM-викликів, $0.39337545 за tokens/стандартним тарифом. [Зріз](../../protocol/hw13-r1-cost-before-doc-CI.json). Останній CI цього документального PR сюди ще не включений: повний підсумок після нього — в підсумковому коментарі PR із звітом. Попередні213/$0.20698305 збережено, N10 повторно не оплачувався. Це тарифна оцінка, не billing; людський час/інфраструктура не включені.

Не змінюю серверні налаштування main; автоматичний merge або release CI-помічнику не делегую. Release не запускаю. Старі N10 labels/proposals/score і старі CI не переписую.

**Залишковий ризик (L03):** невідомий фінансовий сценарій — у наборі лише відомі класи — додаю незалежний кейс перед новим запуском. C03 нестабільний — точна причина не встановлена — потрібне окреме дослідження, без rerun до зеленого. Псевдошлях/хибна формула — вузький FHR цього не бачить — лише ручний PR і незалежний еталон; перегляд при новій моделі або промаху.

## 7. Декларація використання AI і готовність до каскаду

**Декларація використання AI.** Я використав асистента для підготовки YAML і транспорту агента, збору артефактів, підрахунку та чернетки політики/звіту; сам агент походить з офіційного кіта. Від мене — вихідні репозиторії, мандат, бюджет і розмітка B1–B10 до запусків. Критерії ревʼю: порядок комітів, незалежний еталон, фактичні diff-шляхи, незмінність набору/порогів, Read/Compute-дозволи та RED/GREEN з легітимним контролем; результати перевірок — у Generation Review Log.

[Політика](../../docs/self-healing-policy.md): рівно десять рядків; у рядках 3–5 — рівні L07, не ім’я замість правила; у рядку 6 — n/m і інтервали; v0 superseded by v1 збережено в історії. Рядок 7 LRA беру з рядків 3–7 політики. Опційний бот, повтор з іншою моделлю й політика іншої системи — не виконувались.
