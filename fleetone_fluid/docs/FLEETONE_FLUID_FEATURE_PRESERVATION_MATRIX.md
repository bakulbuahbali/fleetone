
# FleetOne Fluid — Feature Preservation Matrix

The active original addon contained 12 non-backup files, no executable ORM model identity and no active XML IDs. Its only ACL targeted a nonexistent scaffold model. The strongest functional intent was the active `docs/folder_file_structure.md`.

| Original active intent | Final disposition | Evidence |
|---|---|---|
| Fluid Ticket Entry | PRESERVED_AND_HARDENED | `fleetone.fluid.ticket` workflow, list/search/form, validation |
| Posted Fluid Ticket archive | MERGE_WITHOUT_LOSS | same canonical ticket row transitions to immutable Posted history; dedicated posted action/list |
| Fluid Type master | PRESERVED_AND_HARDENED | `fleetone.fluid.type` |
| Tank master | MOVE_TO_NAMED_OWNER | #15 `fleetone_fuel`; no duplicate here |
| Pump master | MOVE_TO_NAMED_OWNER | #15 `fleetone_fuel` |
| Contract master | MOVE_TO_NAMED_OWNER | #32 `fleetone_contract` |
| Settings/defaults/tolerances | PRESERVED_AND_HARDENED | `res.company` + `res.config.settings` |
| Unit integration | PRESERVED_AND_HARDENED | inherited Unit smart buttons/history |
| Stock consumption | PRESERVED_AND_HARDENED | Odoo Stock issue/reversal + #13 Inventory ledger |
| Maintenance/PM trigger intent | DEFER_WITH_CONTRACT | future #20/#22 consume posted Fluid/Meter evidence; no reverse dependency |
| Post tagged tickets | PRESERVED_AND_HARDENED | `fleetone.fluid.post.wizard` |
| Pump import wizard | MOVE_TO_NAMED_OWNER | #15 Fuel / #38 Integration |
| Update Tank WAC | MOVE_TO_NAMED_OWNER | #15 Fuel; Inventory #13 remains stock/cost authority |
| Recover tickets | PRESERVED_AND_HARDENED | `fleetone.fluid.recover.wizard` + immutable run evidence |
| Security groups/rules | REWRITE_WITHOUT_LOSS | real Fluid roles + company rules; no generic full CRUD |
| Report intent | PRESERVED_AND_HARDENED | QWeb ticket + pivot/graph operational analysis |
| Optional API controller | DEFER_WITH_CONTRACT | #15/#38; no public scaffold endpoint |
| Commented scaffold controller/models/views/demo | REJECT_WITH_REASON | no executable business behavior; replaced by real domain code |
| Legacy ACL external ID | PRESERVED_COMPATIBLY | repointed to canonical ticket/User rights, unlink denied |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` means every valid active business intent is implemented or explicitly assigned to a named owner; it does not mean commented Odoo scaffolding is shipped as production code.

