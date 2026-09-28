# FleetOne PM — FleetWise Version 6 Parity

| FleetWise behavior | FleetOne PM implementation | Source status |
|---|---|---|
| PM Group identifies a Unit/equipment class | Base `fleetone.pm.group` retained and extended | Implemented |
| PM Group Schedule contains unlimited Repair Codes | unlimited `fleetone.pm.group.line` template items per group | Implemented |
| New/assigned Unit may receive schedules from its PM Group | Unit auto-generation + explicit Create/Update utility | Implemented / hardened |
| EACH repeats by Days/Miles/Hours/Fuel/Other | five interval bases on template and Unit schedule | Implemented |
| AT executes once | successful actual completion moves AT schedule to Completed | Implemented |
| FLOATING advances from actual service | next due anchors to `last_service_*` | Implemented |
| REGULAR advances from scheduled threshold | after established history, next due anchors to previous `last_due_*` threshold | Implemented |
| Service Level provides PM hierarchy | lower-number trigger can include eligible equal/higher-number tasks in the same Unit/PM Group | Implemented |
| Unit PM Schedule allows unlimited PM items | one Unit+Repair Code uniqueness, unlimited distinct Repair Codes | Implemented |
| Unit ID and Repair Code cannot be changed | backend identity lock; Repair Code/template identity also locked once referenced | Implemented / hardened |
| User must enter actual Last Service after template synchronization | dedicated Last Service Baseline wizard, immutable baseline evidence and explicit `history_confirmed` | Implemented / hardened |
| Due PM displays currently due items | live Due Soon/Due/Overdue engine and dedicated Due PM action | Implemented |
| RO close can update PM schedule | PM exports service package + token-protected completion API; later Repair owner integrates one-way | Deferred with explicit contract |
| Reopened RO must not silently reset PM history | PM evidence is immutable; no later reopen can rewrite it without an explicit PM correction design | Implemented boundary |
| Create/Update PM Schedule makes Unit schedules match group template | manager utility creates/updates and optionally suspends removed generated items without deletion | Implemented |
| Meter replacement preserves PM continuity | PM reads Meter lifetime/effective values rather than physical-device reset values | Implemented / hardened |

Primary FleetWise references are PM Group / PM Group Schedule pages **26–28**, Unit PM Schedule page **52**, Due PM page **65**, and Create/Update PM Schedule utility page **116**. Odoo adapts the legacy desktop controls into professional Search/List/Form/Kanban/Pivot/Graph workflows rather than cloning the old UI literally.

