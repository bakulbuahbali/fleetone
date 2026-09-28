
# FleetOne Purchase — Correction Ledger

- Basename-`0*` backups excluded exactly as instructed.
- Original active files inventoried: 12; active executable Purchase business model identities: 0.
- Historical ACL XML ID preserved and hardened instead of silently removed.
- Tutorial controller/model/template scaffolding is not activated as public functionality.
- Purchase Order ownership mapped to standard Odoo Purchase; no second PO engine.
- Receipt/backorder ownership mapped to Odoo Stock; no direct Stock Quant mutation.
- Supplier price ownership mapped to Odoo SupplierInfo; FleetOne adds purchasing policy metadata only.
- Inventory #13 protected owner APIs used for operational weighted-average cost and immutable ledger evidence.
- FleetWise Issue PO, Receive PO, partial receipt/backorder and Automated PO behaviors completed.
- Draft usability hardened so an incomplete Draft can be saved; full business readiness is required only at Check/Issue/Approve.
- Odoo 19 search groups use current compatible structure; production views use `<list>`, not legacy `<tree>`.
- Later addon dependencies #19+ are forbidden and absent.

- Preserved Odoo 19 one-step/two-step approval dispatch while keeping explicit `To Approve` manager-only.
- Added backend role boundary for managed-PO conversion/commercial edits and draft-line mutation.
- Seeded receipt/WAC cost from Odoo discounted purchase unit price and Automated PO estimates from discounted SupplierInfo.
- Made issued evidence side effects idempotent.

