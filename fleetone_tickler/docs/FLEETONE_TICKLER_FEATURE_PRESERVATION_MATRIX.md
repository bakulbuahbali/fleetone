
# FleetOne Tickler — Feature Preservation Matrix

| Source / business intent | Decision | Final treatment |
|---|---|---|
| Active tutorial scaffold | REWRITE_WITHOUT_BUSINESS_LOSS | Replaced with real owner models; commented Hello World routes/tutorial model are not treated as enterprise business behavior. |
| Historical ACL ID | KEEP_AND_HARDEN | `access_fleetone_tickler_fleetone_tickler` now protects `fleetone.vehicle.tickler` for Tickler User, no unlink. |
| `fleetone.vehicle.tickler` | MOVE_TO_NAMED_OWNER + KEEP_AND_HARDEN | 26 fields + 17 methods preserved; Repair Code identity, immutable events and enterprise workflow added. |
| Tickler Category | MOVE_TO_NAMED_OWNER + KEEP_AND_HARDEN | Restored using Base master-code foundation and shared/company scoping. |
| Tickler Template | MOVE_TO_NAMED_OWNER + KEEP_AND_HARDEN | Restored and expanded with real Repair Code defaults. |
| Unit smart integration | KEEP_AND_HARDEN | Odoo `fleet.vehicle` remains sole Unit master; Tickler actions/counters/embedded list added. |
| Due Tickler | KEEP_AND_HARDEN | Due/Overdue/Escalated action plus Attention Window, calendar and analytics. |
| Tagged Ticklers -> RO | DEFER_WITH_CONTRACT | Odoo selection + Repair Handoff Package and stable payload; actual corrective transaction remains later-owned. |
| Pre Trip failed findings | KEEP_AT_TICKLER_BOUNDARY | Fast finding wizard creates Ticklers; no duplicate inspection-history engine. |
| Recall -> Tickler | DEFER_WITH_CONTRACT | Later Recall owner may create Ticklers through normal API; no forward dependency. |
| Old backup manifest forward dependencies | REJECT_AS_PRODUCTION_DEPENDENCY | Later Repair/Recall dependencies violate published #21 position and are not loaded. |



