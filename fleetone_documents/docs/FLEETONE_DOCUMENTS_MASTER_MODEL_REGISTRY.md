# FleetOne Documents — Master Model Registry

| Model / extension | Kind | Decision | Owner | Rationale |
|---|---|---|---|---|
| `fleetone.document.mixin` | abstract | KEEP_AND_HARDEN | `fleetone_documents` | Original reusable document lifecycle/expiry contract. |
| `fleetone.document.type` | persistent | KEEP_AND_HARDEN | `fleetone_documents` | Canonical digital-document classification master. |
| `fleetone.document.tag` | persistent | KEEP_AND_HARDEN | `fleetone_documents` | Canonical document tags. |
| `fleetone.document` | persistent | KEEP_AND_HARDEN | `fleetone_documents` | Canonical digital document header. |
| `fleetone.document.line` | persistent | KEEP_AND_HARDEN | `fleetone_documents` | Canonical file/version evidence backed by `ir.attachment`. |
| `res.company` | extension | KEEP_AND_HARDEN | Odoo + `fleetone_documents` | Original document policy/configuration fields. |
| `fleet.vehicle` | extension | KEEP_AND_HARDEN | Unit remains `fleet.vehicle`; document navigation belongs here. |
| `hr.employee` | extension | KEEP_AND_HARDEN | Odoo Employee remains original Documents bridge; canonical Driver is added separately. |
| `stock.picking` | extension | KEEP_AND_HARDEN | Original standard-stock evidence bridge; no dependency on later FleetOne Inventory. |
| `mail.activity` | extension | KEEP_AND_HARDEN | Native Odoo expiry/review activity bridge. |
| `fleetone.driver.document.type` | compatibility persistent view | MERGE_WITHOUT_LOSS | `fleetone_documents` | Reclaimed from Driver #7 handoff; read-only projection of canonical Document Type, not a second master. |
| `fleetone.driver.document` | compatibility persistent view | MERGE_WITHOUT_LOSS | `fleetone_documents` | Reclaimed from Driver #7 handoff; read-only projection of canonical Documents. |
| `fleetone.driver` | extension | KEEP_AND_HARDEN | `fleetone_driver` owns identity; #10 owns only document navigation fields. |
| `fleetone.component.registry` | extension | KEEP_AND_HARDEN | `fleetone_component` owns component; #10 owns document navigation. |
| `res.partner` | extension | KEEP_AND_HARDEN | Partner remains Odoo master; #10 exposes partner/vendor documents. |
| `fleetone.driver.license` | extension | KEEP_AND_HARDEN | #8 owns license lifecycle; #10 owns digital evidence relation. |
| `fleetone.driver.certification` | extension | KEEP_AND_HARDEN | #8 owner preserved. |
| `fleetone.driver.medical` | extension | MERGE_WITHOUT_LOSS | #8 owner preserved; legacy integer `documents_document_id` remains and receives a typed bridge. |
| `fleetone.driver.training` | extension | KEEP_AND_HARDEN | #8 owner preserved. |
| `fleetone.unit.license` | extension | KEEP_AND_HARDEN | #9 owns regulatory register; #10 owns richer digital evidence. |
| `fleetone.vehicle.license` | extension | KEEP_AND_HARDEN | #9 owner preserved. |
| `fleetone.permit` | extension | KEEP_AND_HARDEN | #9 owner preserved. |
| `res.config.settings` | extension | ADD_AS_SETTINGS_BRIDGE | Company policy fields already existed on `res.company`; editable Odoo settings bridge added. |
| `fleetone.document.upload.wizard` | transient | ADD | Multi-file upload operation. |
| `fleetone.document.link.wizard` | transient | ADD | Link existing Odoo attachment without stealing source ownership. |
| `fleetone.document.reassign.wizard` | transient | ADD | Manager-only controlled reassignment with reason/chatter evidence. |
| `fleetone.vehicle.picture` | persistent | KEEP_WITH_EXISTING_OWNER | `fleetone_vehicle` | Explicitly not redefined in #10; Unit Picture gallery remains #5 responsibility. |
| Repair/Contract/Insurance/Compliance target engines | later domain | DEFER_WITH_CONTRACT | #22/#32/#33/#34 | #10 keeps classification/extension points only; no reverse dependency. |

