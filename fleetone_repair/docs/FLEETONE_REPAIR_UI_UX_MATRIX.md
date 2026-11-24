

# FleetOne Repair — UI/UX Matrix

| Model / owner | Form | List | Search / Analysis | Enterprise actions |
|---|---:|---:|---|---|
| `fleetone.repair.order` | Yes | Yes | Search + Kanban | workflow statusbar, Jobs/Labor/Parts/PM/Ticklers/Part Tx/Updates/Stock/Meter smart navigation, Load PM/Ticklers, Print |
| `fleetone.repair.job` | Yes | Yes | Search + Pivot + Graph | Complete/Reopen Job, Open RO |
| `fleetone.repair.labor` | Yes | Yes | dedicated Search | Open Job; mechanic/vendor-specific fields |
| `fleetone.repair.part` | Yes + statusbar | Yes | dedicated Search | Issue, Sync Issue, Return, Sync Return, Cancel Pending, Open Stock |
| `fleetone.repair.part.transaction` | read-only | read-only | dedicated Search | Open RO / Stock evidence |
| `fleetone.repair.update.log` | read-only | read-only | dedicated Search | Open RO |
| `fleet.vehicle` | inherited | existing | existing | Repairs, Open Repairs, Create RO |
| `fleetone.pm.repair.code` | inherited | existing | existing | Repair Jobs |
| `fleetone.vehicle.pm.schedule` | inherited | existing | existing | Repair Orders |
| `fleetone.vehicle.tickler` | inherited | existing | existing | Repair Orders |
| Tickler Repair Package wizard | inherited | n/a | n/a | Create Repair Orders from package |
| `fleetone.vendor` | inherited | existing | existing | Vendor Repair Orders |
| `fleetone.part` | inherited | existing | existing | Repair Usage |
| `res.config.settings` | inherited app | n/a | n/a | Repair consumption location; Base defaults displayed/reused |

Search coverage is explicit for all six Repair-owned operational/audit browse surfaces. Lists
use Odoo 19 `<list>` with business columns, totals, badges/decorations and real row actions.


