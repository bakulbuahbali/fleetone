
# FleetOne Vendor — UI/UX Matrix Per Model

| Model | Form | List | Search | Advanced workflow / buttons |
|---|---:|---:|---:|---|
| `fleetone.vendor` | Yes | Yes | Yes | Compliance statusbar; Submit/Approve/Block/Reset; PO, Receipt, Contract, Coverage, Rating, History, Contact smart buttons; Locate Vendors by ZIP body button |
| `fleetone.vendor.contract` | Yes | Yes | Yes | Contract lifecycle statusbar; Activate/Suspend/Expire/Renew/Terminate; Documents smart button |
| `fleetone.vendor.contract.line` | Inline / modal | Inline list | Parent-driven | One2many **Duplicate Line** button |
| `fleetone.vendor.price.level` | Yes | Yes | Yes | Archive/Restore utility; vendors related list |
| `fleetone.vendor.terms` | Yes | Yes | Yes | Open Odoo Payment Term body button when bridge exists |
| `fleetone.vendor.tax.code` | Yes | Yes | Yes | FleetWise rates + accounting bridge section |
| `fleetone.vendor.zip.coverage` | Yes | Yes | Yes | Single/range/radius conditional form, service level and availability |
| `fleetone.vendor.service.rating` | Yes | Yes | Yes | Draft→Submitted→Approved/Rejected statusbar; criteria loader; manager approval/rejection |
| `fleetone.vendor.service.rating.line` | Inline | Inline list | Parent-driven | Editable weighted criteria |
| `fleetone.vendor.history` | Yes | Yes | Yes | Draft/Confirmed/Cancelled statusbar; Open Source Document body button |
| `fleetone.vendor.rating` | Vendor tab | Inline list | Parent-driven | Compact original score record; no duplicate standalone workflow |
| `fleetone.vendor.lookup.wizard` | Modal | n/a | n/a | Search button and capability filters |
| `fleetone.vendor.lookup.result` | One2many row | Inline | n/a | **Open Vendor** row button |
| `fleetone.integration.mixin` | Integrated Vendor tab | n/a | n/a | API/helper contract only; no standalone menu |

Statusbars are used only where a real business state exists.  Reference masters
do not receive decorative workflow widgets.

