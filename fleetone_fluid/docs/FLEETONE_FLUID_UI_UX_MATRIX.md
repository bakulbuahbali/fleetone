
# FleetOne Fluid — UI/UX Matrix

| Model / extension | List | Search | Form | Enterprise operations |
|---|---:|---:|---:|---|
| `fleetone.fluid.type` | YES | YES | YES | archive/configuration, thresholds, inventory/cost defaults |
| `fleetone.fluid.ticket` | YES | YES | YES | statusbar, Validate, Tag/UnTag, Post, Sync Stock, Reset, Void/Reverse, Cancel, Print; Unit/Component/Stock/Meter/Inventory/Documents smart buttons; body shortcuts; analysis tabs |
| Posted Fluid Ticket surface | YES read-mostly | reuses Ticket Search | canonical Ticket Form | dedicated Posted/Voided browse action |
| `fleetone.fluid.recovery.run` | YES immutable | YES | YES immutable | Tickets smart/row action |
| Post Tagged wizard | n/a | n/a | modal | batch post real operation |
| Recover wizard | n/a | n/a | modal | sequential recovery + evidence run |
| Void wizard | n/a | n/a | modal | reason-required controlled correction |
| `fleet.vehicle` | inherited | n/a | inherited | Fluid Tickets / Fluid Issues smart buttons + Fluid History One2many row Open |
| `fleetone.component.registry` | inherited | n/a | inherited | Fluid Tickets smart button + Fluid History One2many row Open |
| `stock.picking` | inherited | n/a | inherited | Fluid Ticket smart navigation and protected flow fields |
| `fleetone.document` | inherited | inherited | inherited | Fluid Evidence business-target relation |
| `res.config.settings` | n/a | n/a | inherited | Fluid Management policy block |

Every independently browsed Fluid-owned persistent model has List/Form/Search coverage. Odoo 19 `<search><group>` containers are deliberately attribute-free.

