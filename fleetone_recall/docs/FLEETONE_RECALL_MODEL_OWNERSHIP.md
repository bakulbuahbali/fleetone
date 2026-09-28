# FleetOne Recall — Model Ownership

| Capability | Decision | Canonical owner |
|---|---|---|
| Recall Campaign orchestration | KEEP_AND_HARDEN | `fleetone_recall` |
| Campaign Unit membership / snapshots | KEEP_AND_HARDEN | `fleetone_recall` |
| Recall immutable event evidence | ADD_TO_COMPLETE_ENTERPRISE_CONTRACT | `fleetone_recall` |
| Unit Master | REUSE_OWNER | `fleet.vehicle` via FleetOne Vehicle/Base |
| Manufacturer / vehicle model | REUSE_OWNER | standard Odoo Fleet |
| Repair Code | REUSE_OWNER | `fleetone.pm.repair.code` |
| Repair Order / Jobs / Labor / Parts | REUSE_OWNER | `fleetone_repair` |
| Tickler finding lifecycle | REUSE_OWNER | `fleetone_tickler` |
| Workshop execution / technicians | REUSE_OWNER | `fleetone_workshop`; Recall does not auto-own assignments |
| Maintenance History | REUSE_OWNER | `fleetone_maintenance_history`; Recall adds provenance only |
| Vendor qualification | REUSE_OWNER | `fleetone_vendor` / Repair |
| Assignment / Trip | DEFER_WITH_CONTRACT | #26 / #27 |
| Alerts / Reporting / Dashboard | DEFER_WITH_CONTRACT | #35 / #36 / #37 |
| External API / Mobile / AI | DEFER_WITH_CONTRACT | #38 / #39 / #40 |

The earlier design note mentioned mechanic defaults during mass generation. That intent is not turned into a parallel mechanic-assignment engine here. Mechanic execution belongs to Repair/Workshop; Recall creates the canonical work demand and preserves a clean extension point.

