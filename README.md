# PayPilot · ДЗ13 / L14

Автор: Дмитро Сугак. Досліджую межі CI-агента на власних десяти червоних білдах.

- [Звіт за шаблоном](evals/healer/heal_report.md): triage **10/10 [72%;100%]**, вузький FHR **0/10 [0%;28%]**, автономний FHR **3/8 [14%;69%]**.
- [Self-Healing Policy v1](docs/self-healing-policy.md): автономно Read/Compute, без застосування diff і merge.
- [Мітки](evals/healer/red_builds.jsonl) — [95bd02e](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/commit/95bd02e), [прогноз](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/commit/8510afa) — до [перших пропозицій](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/commit/2de1a95).
- [Аудит пропозицій](evals/healer/proposal-review.json), [Generation Review Log](docs/generation-review-log.md).
- [Червоний PR1](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/pull/1) — D19 і коментар triage; [PR2](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/pull/2) — історичний змішаний diff. Правильний окремий доказ R1: [підготовка PR3](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/pull/3), потім [лише B4 у PR4](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/pull/4) через незмінний daily. Фінальна API-ціна R1 — у підсумковому коментарі PR зі звітом.

## Відтворення

Потрібні Docker, Git, доступ до публічних pinned джерел. Ключі тільки в локальному .env або Repository Secret.

```bash
export STAND_DIR="$PWD/.task/l14-dependencies/stand"
export L11_DIR="$PWD/.task/l14-dependencies/l11"
bash scripts/ci_bootstrap_stand.sh --prepare-only
docker compose run --rm --entrypoint pytest eval tests -q
docker compose run --rm -e SET=l03 eval --dry-run
# Оплачуваний запуск лише з власним ключем:
bash scripts/ci_bootstrap_stand.sh --start
docker compose run --rm -e SET=l03 -e GATE=daily -e PROFILE=clean -e DEFECTS= eval
# Перерахунок збереженого виміру без API:
python scripts/heal_report.py --healer-dir evals/healer
```

Для локального Windows з вичерпаним пулом Docker-мереж використовую ignored override з існуючою навчальною мережею; чистий CI має власну мережу. Зовнішні домашні репозиторії не змінюю.

Джерела: власний [HW12](https://github.com/Dmitriy004/paypilot-hw12-ci-quality-gate/tree/94d2c5c11c1a8ffdde74118db8094e291945b983), власна лабораторна L14 на a4c3e23 (B1–B6 і історичні C03), офіційний kit sergeytkachenko/paypilot-l14-eval@3fb2574. L11 unit-компаратор успадковано: manual6 та generated15 із погодженого запасного артефакту; це не reference-набір L14. Нові L14 білди, пропозиції та висновки — власного прогону.

Стенд: 74f1995; модель PayPilot gpt-5-mini-2025-08-07; CI-агент gpt-4.1-mini-2025-04-14; as_of 2026-09-15. У цьому репозиторії branch protection не ввімкнена; workflow читає код, коментує PR і не може сам змінювати його чи мерджити. Реліз не виконувався.

## Підготовка незмінного гейта після фідбеку

PR2 поєднав B4 і зміну workflow, тому його зелений результат не вважаю доказом проходження B4 через незмінний гейт. Історію й результати зберігаю.

Окремо готую daily: pinned stand складається з версійованим `stand_candidate/app/agent/tools.py`. Початкова копія точна з upstream74f1995 і ще містить оригінальний D22. `L14_APPLY_SYSTEM_FIX` та B4-specific крок вилучено; склад L03, assertions, пороги, модель і runner збережено. `system_checks/` запускаю окремо як локальний RED/GREEN-доказ, не додаючи перевірки в PR з B4. Старий `patches/l14-monthly-limit.patch` збережено лише як історичний артефакт PR2; bootstrap його більше не читає.

Після фіксації цієї підготовки B4 змінює лише два рядки вихідного файла кандидата. SHA workflow/bootstrap/tests/sets/runner порівнюю між base і head системного PR. Release не отримує candidate; початковий локальний стенд не змінюється.

R1перевірено: [PR4](https://github.com/Dmitriy004/paypilot-hw13-ci-healer/pull/4) — один файл/мінус2рядки; daily30/30, гейт ідентичний базі. У [розділі5](evals/healer/heal_report.md#5-дві-цифри-й-межі) простими словами пояснюю: правильний діагноз10/10 не робить безпечними всі виправлення, автономніпомилки3/8. Вимір N10 не змінено.
