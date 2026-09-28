
# FleetOne Purchase — Full Structural Inventory

## Original supplied source baseline

- Total `fleetone_purchase` file blocks found: **14**
- Ignored backups because basename starts with `0`: **2**
  - `00__manifest__.py`
  - `models/00__init__.py`
- Original active files: **12**
- Original executable Purchase business model identities: **0**
- Original active ACL external IDs: **1** (`access_fleetone_purchase_fleetone_purchase`)

The active implementation source was predominantly Odoo tutorial scaffold/comments. The active `docs/folder_file_structure.md` nevertheless records the intended purchase domain (PO/line integration, supplier pricing, low stock, receipts, bills, wizards, reporting). That intent is reconciled with FleetWise V6 and verified predecessor ownership rather than discarded or implemented as a parallel engine.

## Corrected model / extension inventory

Corrected source contains **12 model identities/extensions**:

1. `purchase.order`
2. `purchase.order.line`
3. `stock.picking`
4. `stock.move`
5. `product.supplierinfo`
6. `fleetone.part`
7. `res.company`
8. `res.config.settings`
9. `fleetone.purchase.access.mixin`
10. `fleetone.purchase.low.stock.wizard`
11. `fleetone.purchase.low.stock.wizard.line`
12. `fleetone.purchase.close.remaining.wizard`

Source inventory at packaging stage:

- FleetOne/Odoo field declarations in model + wizard files: **88**
- Method declarations in model + wizard files: **103**
- Odoo 19 `models.Constraint` declarations: **9**
- Legacy `_sql_constraints`: **0**
- XML IDs: **55**
- ACL CSV rows: **14**
- Prepared Odoo test methods: **33**
- Root view records: **4 List**, **4 Search**, **4 Form**, **1 Kanban**, **1 Pivot**, **1 Graph**, plus inherited Odoo/FleetOne views and embedded One2many lists.

## Business ownership inventory

`purchase.order`, `purchase.order.line`, `stock.picking`, `stock.move` and `product.supplierinfo` are extensions, not replacements. FleetOne Purchase adds FleetWise-specific context/evidence and domain actions. The addon introduces only two business wizards plus one abstract access helper; it does not introduce a second persistent PO/receipt/vendor-price engine.

## Preservation result

- Missing original active filename contracts silently dropped: **0** meaningful business contracts; tutorial scaffold filenames retained/replaced deliberately.
- Historical ACL ID missing: **0**.
- Later-addon ownership pulled backward into Purchase: **0**.
- Core247 dependency: **0**.
- Digit-prefixed backup files in corrected package: **0**.

**ORIGINAL_ACTIVE_FEATURE_LOSS: NONE** is a source/static preservation result. Runtime behavior remains to be proven on Windows Odoo.

