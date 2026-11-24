


# FleetOne Fuel — Feature Preservation Matrix

The active original addon contains 12 non-backup files after the user-defined digit-prefix exclusion. It has no executable production ORM Fuel domain; its strongest active functional intent is `docs/folder_file_structure.md`.

| Original active intent | Final disposition |
|---|---|
| Fuel Ticket Entry draft/posted | PRESERVED_AND_HARDENED — canonical Fuel Ticket lifecycle |
| Posted Fuel Ticket table | MERGE_WITHOUT_LOSS — Posted/Voided states on canonical ticket, dedicated action/history |
| Fuel Type / Type Fluid parameters | PRESERVED_AND_HARDENED — Fuel-specific Type master |
| Tank Code | PRESERVED_AND_HARDENED — Odoo Stock-backed Tank master |
| Pump Code | PRESERVED_AND_HARDENED — Pump↔Tank master |
| MPG/GPH bounds and validation | PRESERVED_AND_HARDENED — sequential ticket analytics + Base/company policy |
| Tank capacity validation | PRESERVED_AND_HARDENED — Unit tank capacity and Tank physical policy |
| Post Tagged Tickets | PRESERVED_AND_HARDENED — controlled batch wizard |
| Recalculate Tickets | PRESERVED_AND_HARDENED — recalculates efficiency evidence only |
| Fuel Pump Interface file import | PRESERVED_AND_HARDENED — safe UTF-8 CSV to Draft Fuel Tickets |
| Recover Fluid/Fuel Tickets | PRESERVED_AND_HARDENED — recovery wizard + immutable run evidence |
| Update Tank WAC | PRESERVED_AND_HARDENED — real stock receipt + Inventory WAC service |
| Inventory integration | PRESERVED_AND_HARDENED — Odoo Stock + Inventory Master/Ledger authority |
| Cost per mile/hour | PRESERVED_AND_HARDENED — cost-per-meter + MPG/GPH fields; no duplicate accounting |
| Vehicle fuel history/cache | PRESERVED_AND_HARDENED — computed Unit smart summary/history |
| Auto-PO / Purchase | DEFER_WITH_CONTRACT — #18 `fleetone_purchase` |
| Alerts integration | DEFER_WITH_CONTRACT — #35 `fleetone_alerts` |
| Dashboard/cross-domain reporting | DEFER_WITH_CONTRACT — local analysis here, global #36 later |
| External API/provider integration | DEFER_WITH_CONTRACT — #38 |
| Mobile API | DEFER_WITH_CONTRACT — #39 |
| Generic scaffold controller/models/templates/demo | REJECT_WITH_REASON — commented/nonfunctional scaffold, no business capability |
| Legacy ACL XML ID | PRESERVED_COMPATIBLY — repointed to Fuel Ticket User rights, unlink denied |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` means valid active business intent is implemented or explicitly assigned to its named owner; it does not mean nonfunctional scaffold is shipped.
