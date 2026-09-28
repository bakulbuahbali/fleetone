
# FleetOne Supplies — Downstream Contract Matrix

| Later owner | Stable Supplies contract | Boundary |
|---|---|---|
| #18 `fleetone_purchase` | may analyze supplies consumption history when planning replenishment | Supplies does not create POs |
| #19 `fleetone_tire` | may coexist with generic Part issues where semantically valid | Tire lifecycle remains separate |
| #20 `fleetone_pm` | may read consumption context only | No PM generation here |
| #22 `fleetone_repair` | owns RO-specific parts consumption | Supplies transactions are explicitly non-RO |
| #26 `fleetone_assignment` | may read Unit/employee issue history | No assignment engine here |
| #35 `fleetone_alerts` | may monitor unusual supplies consumption | No reverse dependency |
| #36 `fleetone_reporting` | reads Supplies and immutable inventory evidence | No report-owner reverse dependency |
| #37 `fleetone_dashboard` | consumes counts/value/status metrics | No dashboard code here |
| #38 `fleetone_integration` | must call secured owner workflows rather than mutate evidence | Direct ledger write forbidden |
| #39 `fleetone_mobile` | may expose normal secured Supplies actions | Backend authorization remains authoritative |
| #40 `fleetone_ai_predictive` | may consume historical issue facts | History remains immutable |

