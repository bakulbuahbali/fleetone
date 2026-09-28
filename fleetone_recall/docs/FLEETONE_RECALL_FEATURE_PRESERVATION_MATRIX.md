# FleetOne Recall — Feature Preservation Matrix

| Original/FleetWise capability | Decision | Final evidence |
|---|---|---|
| Campaign master | KEEP_AND_HARDEN | `models/recall_campaign.py` |
| Manufacturer/model/Repair Code | KEEP_AND_HARDEN | canonical predecessor/standard models |
| RO vs Tickler mode | KEEP_AND_HARDEN | `action_type` + controlled generator |
| Detailed instructions | KEEP_AND_HARDEN | campaign + generated work description |
| Unlimited Units | KEEP_AND_HARDEN | One2many Unit line |
| Employee/location/department display | KEEP_AND_HARDEN | immutable Unit snapshots |
| Select Units | KEEP_AND_HARDEN | selection wizard with filters |
| Mass create action | KEEP_AND_HARDEN | generation wizard + list-bound server action |
| Close campaign | KEEP_AND_HARDEN | manager close/cancel wizard |
| Vehicle Recall smart history | KEEP_AND_HARDEN | `fleet_vehicle_inherit.py` |
| RO Recall backlink | KEEP_AND_HARDEN | protected Repair extension |
| Tickler Recall backlink | KEEP_AND_HARDEN | protected Tickler extension |
| State/progress statistics | KEEP_AND_HARDEN | computed campaign metrics + analytics |
| Security groups/rules | KEEP_AND_HARDEN | five-role hierarchy + company rules |
| Sequence | KEEP_AND_HARDEN | `RECALL/%(year)s/` |
| Reminder cron | KEEP_AND_HARDEN | bounded idempotent activity scheduling |
| Mail intent | KEEP_AND_HARDEN | launch/completion templates, no unsolicited send |
| Reports | KEEP_AND_HARDEN | Recall Brief + Progress QWeb PDF |
| Tests | KEEP_AND_HARDEN | structural/security/workflow contract tests |
| Generic commented HTTP scaffold | REJECT_WITH_REASON | no Recall public-route requirement |
| Generic commented placeholder/demo | REJECT_WITH_REASON | not business functionality |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` refers to business/source intent and does not claim runtime success.

