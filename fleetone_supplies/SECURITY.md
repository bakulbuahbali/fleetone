
# FleetOne Supplies — Security Contract

FleetOne Supplies owns a dedicated privilege and role hierarchy so that possession of generic Inventory rights does not automatically authorize employee supplies issues.

- **Supplies Viewer** — read Supplies documents/lines and permitted recipient/Unit/Part context; implies Inventory Viewer.
- **Supplies User** — Viewer + Inventory User; create/edit Draft documents, check availability, mark Ready, post through Odoo Stock and synchronize stock results; no unlink.
- **Supplies Auditor** — read-only posted evidence and cost visibility; implies Inventory Auditor.
- **Supplies Manager** — User + Auditor + Inventory Manager; configure Supplies policy and cancel/reset/delete only where lifecycle rules permit.

Multi-company rules restrict `fleetone.supplies.tx` and `.line` to `company_ids`. Supporting Driver reads are company-scoped; Unit reads are company-scoped and restricted to real FleetOne Units (`fleetone_unit_id != False`). Supporting ACLs are read-only.

Backend protections reject direct RPC/import mutation of workflow state, document sequence, posting audit, Stock links and line posting evidence. Stock Picking/Move links require an in-process module-private object capability; the object cannot be serialized by normal RPC callers. Posted Inventory Transaction rows are immutable in `fleetone_inventory`.

No production Supplies model uses broad `sudo()`. No public controller is shipped. UI `groups`, `readonly` and `invisible` attributes improve usability but never replace ACL, record-rule or backend action authorization.

