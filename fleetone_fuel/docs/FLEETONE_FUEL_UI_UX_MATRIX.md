


# FleetOne Fuel — UI/UX Matrix

| Model / extension | List | Search | Form | Enterprise operations |
|---|---:|---:|---:|---|
| `fleetone.fuel.type` | YES | YES | YES | clean master, archive, efficiency policy |
| `fleetone.fuel.tank` | YES | YES | YES | statusbar, Activate/Hold/Retire, Update Tank, Pumps/Tickets/Receipts/Inventory smart buttons, Pump One2many |
| `fleetone.fuel.pump` | YES | YES | YES | statusbar, Activate/Hold/Retire, Tank/Tickets smart navigation |
| `fleetone.fuel.ticket` | YES | YES | YES | statusbar, Validate, Tag/UnTag, Post, Sync Stock, Reset, Void/Reverse, Cancel, Print; Unit/Tank/Pump/Meter/Stock/Inventory/Documents smart buttons; body Meter/Previous actions |
| `fleetone.fuel.tank.receipt` | YES | YES | YES | statusbar, Post/Receive, Sync, Cancel; Tank/Stock/Ledger smart buttons |
| `fleetone.fuel.import.batch` | YES | YES | YES read-only | statusbar, Tickets smart button, One2many row Ticket button |
| `fleetone.fuel.import.line` | YES | YES | YES read-only | immutable import evidence |
| `fleetone.fuel.recovery.run` | YES | YES | YES read-only | Tickets smart button |
| `fleet.vehicle` | inherited | inherited | inherited | Fuel Tickets/Alerts smart buttons + Fuel History page |
| `stock.picking` | inherited | standard | inherited | Fuel Source smart button |
| `fleetone.document` | standard | standard | inherited | typed Fuel evidence |
| `res.config.settings` | n/a | n/a | inherited | Fuel policy block |
