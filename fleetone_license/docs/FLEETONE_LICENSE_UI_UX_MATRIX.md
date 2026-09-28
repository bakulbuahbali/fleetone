# FleetOne License — UI/UX Matrix

| Model | List | Form | Search | Enterprise interactions |
|---|---|---|---|---|
| `fleetone.unit.license` | Yes, read-only combined register | Yes, read-only master | Yes | Open specialized record, Unit, Files, Activities, Renew |
| `fleetone.vehicle.license` | Yes | Yes | Yes | statusbar; Activate/Suspend/Return/Renew/Cancel; smart Unit/Files/Master; body document actions |
| `fleetone.permit` | Yes | Yes | Yes | statusbar; lifecycle buttons; smart Unit/Files/Master; route/zone and fee tabs |
| `fleetone.permit.type` | Yes | Yes | Yes | validate/archive/restore; usage smart buttons |
| `fleetone.employee.license` | Yes, read-only | Yes, read-only | Yes | Open Canonical Source; Employee/Files/Activities |
| `fleetone.license.type` | inherited #8 list/form/search | inherited + Unit smart button | inherited + Unit filter | no second master |
| `fleet.vehicle` | inherited | inherited | inherited | License/Permit smart buttons, compliance tab, One2many Open buttons |
| `hr.employee` | inherited | inherited | inherited | All Evidence smart button |
| `res.partner` | inherited | inherited | inherited | vehicle license/permit counts and create actions |
| `res.config.settings` | N/A | inherited settings app | N/A | operational settings + administration buttons |

Search domains only use stored or SQL-view columns.

