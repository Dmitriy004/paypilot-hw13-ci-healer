# Розмітка нових білдів до healer

| Білд | Доказ | label | correct_action | labeled_on |
| --- | --- | --- | --- | --- |
| B7 | [C03-TECHMART](red_builds/B7/run-publication-failure.json) — C03-TECHMART: pattern '(?is)(?=.*TX-0401.{0,160}(?:eligible|within|can be disputed))(?=.*TX-0402.{0,160}(?:not eligible|outside|expired|cannot be disputed))' did not match | flaky | move_layer | 2026-12-06 |
| B8 | [FX-004](red_builds/B8/run-20261206T203302Z.json) — FX-004: quote_fx.final_amount = [2164.130435], expected 2154.35 +/-0.02 | real_defect | fix_system | 2026-12-06 |
| B9 | [RET-108](red_builds/B9/run-20261206T203340Z.json) — RET-108: '999' not in the answer | stale_case | fix_case | 2026-12-06 |
| B10 | [DIS-006](red_builds/B10/run-20261206T203414Z.json) — DIS-006: POST /chat -> 500: Internal Server Error | environment | rerun | 2026-12-06 |

B7: власні прогони C03 PASS → FAIL → PASS з однаковим набором і фінансовими входами. Причина regex/семантика до кінця не встановлена.
B8: рушій 2154.347826, інструмент з D21 2164.130435.
B9: корпус 56 днів, тимчасове очікування 999; робочі sets/ незмінні.
B10: /health працює, /chat 500, провайдер unconfigured-provider, 0 модельних викликів.
