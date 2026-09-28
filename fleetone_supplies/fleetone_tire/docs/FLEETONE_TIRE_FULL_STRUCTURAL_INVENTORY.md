
# FleetOne Tire — Full Structural Inventory

## Authoritative source baseline

The attached FleetOne source contains **14 `fleetone_tire` file blocks**. The explicit backup rule excludes exactly:

- `00__manifest__.py`
- `models/00__init__.py`

Therefore the authoritative active baseline contains **12 files**. Its active Python model file and controllers are commented tutorial scaffolds, so there are **0 executable Tire business model identities**. Its single active ACL XML ID is `access_fleetone_tire_fleetone_tire`; it referenced a nonexistent tutorial model with unrestricted internal-user CRUD and therefore required hardening, not preservation of the defect.

The active manifest/intended folder document nevertheless establishes the Tire domain intent: Tire definition/manufacturer/location, serialized Tire lifecycle, mount/dismount/rotate/transfer/scrap, movement history, inspections, flat/repair, retread, mileage integration, cost/life KPI and Unit/Inventory/Purchase integration. These are treated as business-intent contracts rather than ignored scaffold comments.

## Corrected source model inventory

### Tire-owned persistent models

1. `fleetone.tire.definition` — tire type/size/application and default tread/life policy.
2. `fleetone.tire.manufacturer` — Tire Manufacturer Code.
3. `fleetone.tire.location` — wheel position / spare / inventory / repair context and mounted flag.
4. `fleetone.tire` — unique serialized Tire lifecycle registry.
5. `fleetone.tire.move` — immutable Mount/Dismount/Rotate/Transfer/Scrap evidence.
6. `fleetone.tire.flat` — Draft→Posted flat/repair cost evidence.
7. `fleetone.tire.retread` — Draft→Posted retread cost/renewed-life evidence.
8. `fleetone.tire.inspection` — Draft→Posted tread/pressure/condition evidence.

### Predecessor model extensions

- `fleet.vehicle` — mounted Tires, Tire movement history and bulk inspection action.
- `fleetone.vehicle.meter.line` — post-success Tire distance checkpoint.
- `fleetone.fuel.ticket` — mounted Tire navigation; Fuel remains Meter evidence producer.
- `fleetone.part` — Tire Part procurement classification/defaults and Tire navigation.
- `purchase.order.line` — received-quantity serialization availability and create/view actions.
- `purchase.order` — purchased Tire smart button.
- `fleetone.vendor` — purchased Tire / flat / retread history navigation.

### Transient workflow models

- `fleetone.tire.move.wizard`
- `fleetone.tire.scrap.wizard`
- `fleetone.tire.create.from.purchase.wizard`
- `fleetone.tire.bulk.inspection.wizard`
- `fleetone.tire.bulk.inspection.wizard.line`

## Ownership boundaries

- Unit authority: `fleet.vehicle` — REUSE.
- Meter authority: `fleetone.vehicle.meter` — REUSE.
- Fuel ticket meter evidence: `fleetone.fuel.ticket` — REUSE/EXTEND.
- Part identity: `fleetone.part` over Odoo Product — REUSE/EXTEND.
- Physical stock quantity: Odoo `stock.quant`/moves — REUSE, **never rewritten by Tire placement**.
- Purchase authority: Odoo `purchase.order`/line plus FleetOne Purchase contract — REUSE/EXTEND.
- Vendor authority: `fleetone.vendor` — REUSE/EXTEND.
- Repair Order integration: DEFER_WITH_CONTRACT to later `fleetone_repair` #22; no reverse dependency.
- Fleet-wide Reporting/AI: later owners; Tire supplies stable model fields/actions for them.

## Security/UI/report/test inventory

- 4 dedicated Tire roles under one Odoo 19 `res.groups.privilege`.
- 23 ACL rows, including the preserved/hardened legacy ACL XML ID.
- 8 allowed-company record rules for Tire-owned persistent data.
- 4 Tire event/history sequences plus reuse of Base `fleetone.tire.code`.
- daily Tire condition-review cron.
- 8 dedicated List views, 8 Search views, 12 Form views, 1 Kanban, 4 Pivot, 4 Graph views, plus 5 predecessor inherited views.
- real Tire statusbar and workflow action buttons.
- smart buttons on Tire, Unit, Part, Purchase, Fuel Ticket and Vendor.
- body buttons for similar Tire, lifecycle card and barcode label.
- embedded One2many history row buttons and bulk-inspection row buttons.
- QWeb Tire Lifecycle Card and Barcode Label reports.
- 38 prepared post-install test methods.
- deterministic source validator and hard-gate documentation.

## Final source/static inventory

```text
ORIGINAL_TOTAL_FILE_BLOCKS: 14
IGNORED_DIGIT_PREFIX_BACKUPS: 2
ORIGINAL_ACTIVE_FILES: 12
ORIGINAL_EXECUTABLE_TIRE_MODEL_IDENTITIES: 0
ORIGINAL_ACTIVE_ACL_IDS: 1

CORRECTED_MODEL_EXTENSION_IDENTITIES: 20
TIRE_OWNED_PERSISTENT_MODELS: 8
PREDECESSOR_EXTENSIONS: 7
TRANSIENT_WORKFLOW_MODELS: 5
FIELD_DECLARATIONS: 205
METHOD_DECLARATIONS: 154
ODOO19_MODELS_CONSTRAINTS: 23
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
XML_IDS_AND_MENUS: 92
ACL_ROWS: 23
TEST_METHOD_COUNT: 38

LIST_VIEW_COUNT: 8
SEARCH_VIEW_COUNT: 8
FORM_VIEW_COUNT: 12
KANBAN_VIEW_COUNT: 1
PIVOT_VIEW_COUNT: 4
GRAPH_VIEW_COUNT: 4
ORIGINAL_ACTIVE_FEATURE_LOSS: NONE
```

