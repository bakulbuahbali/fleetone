
# FleetOne Purchase — Enterprise Completeness Matrix

| Dimension | Source status | Evidence | Runtime status |
|---|---|---|---|
| Project identity / addon #18 boundary | PASS | Guardrail + one-way manifest dependencies | N/A |
| Original active file inventory | PASS | 14 total / 12 active / 2 basename-0 backups | N/A |
| Original active feature preservation | PASS source-static | Preservation ledger and feature matrix | Runtime behavior pending |
| FleetWise Purchase Order parity | PASS source | Vendor/location/parts/freight/tax snapshot/FleetOne total incl. freight/Issue PO/immutability | Runtime pending |
| FleetWise Receive PO parity | PASS source | Actual receipt qty/cost, partial/backorder, approver evidence, immutable Done receipt | Runtime pending |
| FleetWise Automated PO parity | PASS source | Low-stock load, vendor/selectable Parts, Create PO, Quick Receive, preview/report | Runtime pending |
| Odoo Purchase authority | PASS | Extends `purchase.order` / line; no parallel PO model; native one-step/two-step approval preserved | Runtime pending |
| Odoo Stock authority | PASS | Receipt/backorder via Picking/Move; no direct `stock.quant` mutation | Runtime pending |
| FleetOne Inventory integration | PASS source | Protected Inventory Master WAC + immutable `purchase` transaction owner API | Runtime pending |
| Vendor integration | PASS source | Qualified Parts Supplier + Purchase/Receipt Vendor History | Runtime pending |
| Vendor price integration | PASS source | Standard SupplierInfo + FleetOne metadata + discounted net price basis | Runtime pending |
| Vendor Bills integration | PASS source | Standard Odoo `action_view_invoice`; no duplicate accounting engine | Runtime pending |
| Partial/backorder evidence | PASS source | Before-cost snapshot before Done; only actual Done quantity ledgered | Runtime pending |
| Close remaining control | PASS source | Manager-only short-close without modifying issued ordered qty | Runtime pending |
| Data integrity / constraints | PASS source-static | 9 `models.Constraint` + business validation | DB enforcement pending |
| Dedicated Purchase security | PASS source review | Viewer/User/Auditor/Manager, ACL, company rules, backend guards/tokens; generic Odoo Purchase user cannot enter FleetOne governance | Permission tests pending |
| Professional form design | PASS source | PO/receipt workflow, statusbar, smart/body/row actions, chatter | Rendering pending |
| Search views | PASS source | 4 independently browsed Purchase search views | Rendering pending |
| Enterprise list quality | PASS source | Odoo 19 `<list>`; no production `<tree>` | Rendering pending |
| Analysis UI | PASS source | PO kanban + Purchase line pivot/graph | Rendering pending |
| Configuration | PASS source | default receipt location, receipt approver policy, reorder target | Runtime pending |
| Reports | PASS source | PO, Receipt Evidence, Low Stock Review | QWeb rendering pending |
| Human-friendly code | PASS | focused files, explicit methods, shallow owner integration | N/A |
| Useful comments | PASS | ownership/security/snapshot decisions documented in code | N/A |
| Prepared tests | PASS source | 33 post-install test methods | **NOT EXECUTED HERE** |
| Static validator | PASS when generated evidence is green | `scripts/validate_manifest.py` | N/A |
| Fresh Windows Odoo install | PENDING | required acceptance | NOT RUN |
| Upgrade/idempotency | PENDING | required acceptance | NOT RUN |
| Production readiness | PENDING | requires runtime/environment evidence | NOT CLAIMED |

Canonical source phase status: **SOURCE_READY_FOR_WINDOWS_INSTALL_TEST**. This does not mean runtime PASS, FINAL/FROZEN, or production-ready.

