# FleetOne Documents — Odoo 19 Community

`fleetone_documents` is addon #10 in the FleetOne development order. It provides the standalone FleetOne digital-document control layer for Units, Drivers, Components, regulatory evidence, vendors/partners, and stock-picking evidence while preserving the active original FleetOne Documents source contract.

## Architecture

The canonical digital document header is `fleetone.document`; file/version evidence is `fleetone.document.line` backed by Odoo `ir.attachment`. No filesystem path is treated as the business source of truth.

The addon integrates only with standard Odoo and completed predecessor FleetOne addons #1–#9. It has no Core247 dependency and no dependency on later FleetOne addons.

Canonical predecessor ownership is preserved:

- Unit: `fleet.vehicle`
- physical component: `fleetone.component.registry`
- Driver: `fleetone.driver`, with the original HR Employee relation retained
- Driver License / Certification / Medical / Training: addon #8
- Unit License / Vehicle License / Permit: addon #9
- Unit Picture gallery: remains owned by `fleetone_vehicle`; this addon does not redefine `fleetone.vehicle.picture`

The Driver-owned legacy identities `fleetone.driver.document.type` and `fleetone.driver.document` are reclaimed from the explicit #7 handoff as read-only compatibility registers over the canonical Documents engine. They do not become a second document engine.

## Enterprise document workflow

Documents use the real lifecycle:

`Draft → Active → Expired / Archived / Cancelled`

State changes are backend-controlled. Document Officers validate/transition records; Managers control reassignment and exceptional deletion under company retention policy. UI hiding is not used as a security boundary.

Each document can contain multiple version/file lines. Upload, link-existing, version-current, archive, open/download, expiry-review activities, confidentiality, compliance, and company isolation are implemented as business operations.

## Odoo 19 hardening

- Active basename-`0*` backup/history files are excluded from the corrected package.
- Legacy `_sql_constraints` are not used; active constraints use `models.Constraint`.
- Odoo 19 `<list>` views and direct `invisible` / `required` expressions are used.
- `check_access()` is used for combined access-right/record-rule enforcement on protected object operations.
- The original broken scaffold ACL XML ID is preserved but repointed to the real canonical model and FleetOne Documents role.
- No generic `base.group_user` full-CRUD ACL is introduced.

## Enterprise UI

Professional form/list/search views are provided for Document, Document Version, Document Type, Document Tag, and both Driver compatibility registers. The Document form includes a real statusbar, workflow actions, smart buttons, Upload/Link/Reassign body actions, target-specific tabs, file-version One2many row actions, badges, ribbons, chatter, and compliance indicators.

Smart-button/navigation integration is added to Unit, FleetOne Driver, HR Employee, Component Registry, Partner/Vendor, Driver License/Certification/Medical/Training, Unit License/Vehicle License/Permit, and Stock Picking.

## Validation status

This package is source/static validated for Windows install testing. Odoo runtime installation, upgrade, and Odoo tests are deliberately separate acceptance gates and are not claimed as executed here.

See `docs/FLEETONE_DOCUMENTS_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md` and `docs/RUNTIME_TESTING.md`.

