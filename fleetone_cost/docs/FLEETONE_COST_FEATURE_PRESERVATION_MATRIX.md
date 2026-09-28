# FleetOne Cost — Feature Preservation Matrix

| Original capability | Decision | Corrected result |
|---|---|---|
| `fleetone.cost.code` | KEEP_AND_HARDEN | Same model/table; Base remains owner, Cost extends it |
| Cost Tag | KEEP_AND_HARDEN | Preserved; unsafe blank-group CRUD fixed |
| Cost Dimension | KEEP_AND_HARDEN | Preserved; Odoo 19 constraint + full UI |
| Cost Analytics | KEEP_AND_HARDEN | Preserved; recompute security, lock/actions, source navigation |
| Fleet Service extension | KEEP_AND_HARDEN | Native Odoo service model enriched |
| Fleet Contract extension | KEEP_AND_HARDEN | Native Odoo contract model enriched |
| service/contract `company_id`,`currency_id` redeclarations | CANONICAL_ODOO_REPLACEMENT | Native Odoo 19 fields retained; no dangerous override |
| legacy SQL constraints | REWRITE | `models.Constraint` + Python NULL/shared backstops |
| stale `fleet.vehicle.cost` views | REWRITE_WITHOUT_LOSS | Original active XML IDs migrated to Service; Contract views added |
| seeds/sequences/templates/cron | KEEP_AND_HARDEN | Original active XML IDs preserved |
| settings view-only placeholders | COMPLETE | Real company/settings fields implemented |

