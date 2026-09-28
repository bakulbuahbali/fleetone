# FleetOne Meter — UI/UX Matrix Per Model

| Model / extension | Form | List | Search | Enterprise workflow/navigation |
|---|---:|---:|---:|---|
| `fleetone.vehicle.meter` | Yes | Yes | Yes | statusbar; Record Reading; Create New Meter; Set Primary; Retire/Reactivate; smart buttons for Unit, Readings, Replacements, Odoo Odometer, Documents; One2many row Open |
| `fleetone.vehicle.meter.line` | Yes | Yes | Yes | Draft/Posted/Void statusbar; Post; Reset; Void; Meter/Tracker/Documents smart navigation; body Add Document |
| `fleetone.meter.replacement` | Yes | Yes | Yes | immutable evidence form; old/new Meter and Documents smart navigation |
| `fleetone.meter.rule` | Yes | Yes | Yes | professional configuration form/list/search with active/priority scope |
| `fleet.vehicle` | inherited | inherited | predecessor | Meter smart buttons, current primary summary, Meters tab, Record Reading/Create Primary/Replace actions, One2many row navigation |
| `fleetone.tracker.unit` | inherited | predecessor | predecessor | Meter smart button, authoritative primary meter summary, Record Reading |
| `fleetone.tracker.history` | inherited | predecessor | predecessor | Validate Meter, Create Meter Reading, Meter Reading smart button, Meter Bridge tab |
| `fleetone.transfer.unit.wizard` | inherited | N/A | N/A | company-policy bridge mode shown in transfer workflow |
| `fleetone.document` | inherited | inherited | inherited | Meter scope/filter and Meter/Reading/Replacement linkage fields |
| `res.config.settings` | inherited | N/A | N/A | Meter Policy block |
| `fleetone.wiz.create.new.meter` | Yes | N/A | N/A | controlled cutover preview and confirmation |
| `fleetone.meter.recalculate.wizard` | Yes | N/A | N/A | controlled Recover/Recalculate operation |
| `fleetone.meter.close.gap.wizard` | Yes | N/A | N/A | controlled missing/back-dated evidence insertion |

## Odoo 19 search-view rule

Every dedicated Meter search view uses attribute-free `<group>` containers. Legacy `<group expand="0" string="Group By">` patterns are forbidden by the static gate.

