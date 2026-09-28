
# FleetOne Purchase — UI/UX Matrix Per Model

| Model / extension | User-facing | Form | List | Search | Analysis | Enterprise actions |
|---|---:|---:|---:|---:|---:|---|
| `purchase.order` FleetOne-managed | Yes | Custom professional form | Yes | Yes | Kanban | Check, Issue, Approve, Close Remaining; statusbar; 7 smart navigations incl. Bills; duplicate/print body buttons; Part row buttons; chatter |
| `purchase.order.line` | Yes / embedded + analysis | Embedded in PO | Yes standalone analysis | Yes | Pivot + Graph | Open Part, Location Inventory, Vendor Price |
| `stock.picking` FleetOne PO receipt | Yes | Inherited canonical Odoo form | Yes Purchase-receipt list | Yes | via Purchase line analysis | Check Receipt, Receive PO, Sync, PO/ledger smart buttons, print evidence, move row buttons |
| `stock.move` Purchase receipt | Embedded | Canonical + embedded evidence | Embedded | via receipt/line search | n/a | Open Part / Inventory Master evidence |
| `product.supplierinfo` | Yes | Yes | Yes | Yes | n/a | FleetOne Vendor/Part policy maintenance |
| `fleetone.part` | Existing predecessor | Inherited | Existing | Existing | n/a | Purchase Orders + Vendor Prices smart buttons |
| `res.config.settings` | Manager | Inherited FleetOne app | n/a | n/a | n/a | Purchase default location, approver policy, reorder target |
| `fleetone.purchase.low.stock.wizard` | User modal | Yes | One2many | n/a | low-stock preview | Load, Preview, Print, Create PO, Create Quick Receipt; row Part/Inventory/Vendor buttons |
| `fleetone.purchase.close.remaining.wizard` | Manager modal | Yes | n/a | n/a | n/a | Confirm with mandatory reason |
| `fleetone.purchase.access.mixin` | No | n/a | n/a | n/a | n/a | backend authorization API only |

Search-view requirement applies to independently browsed persistent Purchase surfaces. Existing predecessor masters reuse their established search experience rather than duplicating it.

