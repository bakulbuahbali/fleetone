# FleetOne Documents — Feature Preservation Matrix

| Original / handed-off capability | Decision | Corrected evidence |
|---|---|---|
| Central document header | KEEP_AND_HARDEN | `fleetone.document` original active fields/methods retained; enterprise target links/security added. |
| Common document lifecycle/expiry mixin | KEEP_AND_HARDEN | `fleetone.document.mixin` retained; date refresh handled by daily cron. |
| File/version lines | KEEP_AND_HARDEN | `fleetone.document.line` retained; upload/link/current/open/download controls added. |
| Document Type | KEEP_AND_HARDEN | Full original master retained with professional UI/security. |
| Document Tag | KEEP_AND_HARDEN | Full original master retained with professional UI/security. |
| Unit document integration | KEEP_AND_HARDEN | Original `fleet.vehicle` fields/methods retained; inherited enterprise tab/smart buttons. |
| Employee document integration | KEEP_AND_HARDEN | Original `hr.employee` contract retained; canonical `fleetone.driver` navigation also added. |
| Stock Picking evidence | KEEP_AND_HARDEN | Original standard Odoo picking bridge retained and surfaced in UI. |
| Company document policies | KEEP_AND_HARDEN | All original `res.company` fields/methods retained; settings bridge added. |
| Expiry activities | KEEP_AND_HARDEN | Original `mail.activity` bridge retained; expiry scheduling backend-secured. |
| Original broken scaffold ACL | REWRITE_WITHOUT_ID_LOSS | Original ACL XML ID preserved and repointed to `fleetone.document`; generic internal-user full CRUD removed. |
| Driver document type (#7 handoff) | MERGE_WITHOUT_LOSS | Compatibility identity backed by canonical `fleetone.document.type`. |
| Driver document (#7 handoff) | MERGE_WITHOUT_LOSS | Compatibility identity backed by canonical `fleetone.document`; all handed-off fields/method names preserved. |
| Driver medical `documents_document_id` (#8) | MERGE_WITHOUT_LOSS | Integer field remains untouched; typed `documents_document_ref_id` bridge added. |
| Unit/Vehicle License/Permit digital evidence (#9) | KEEP_AND_HARDEN | One2many relations and smart actions point to canonical #10 documents; #9 lifecycle remains owner. |
| Unit Picture | KEEP_WITH_NAMED_OWNER | Remains `fleetone_vehicle`; no duplicate picture model in #10. |
| Repair document bridge placeholder | DEFER_WITH_CONTRACT | Original blank source file retained but not imported because Repair is #22. |
| Contract/Insurance/Compliance scopes | DEFER_WITH_CONTRACT | Classification preserved; direct later-model links intentionally not created yet. |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` is a source preservation statement, not a runtime statement.

