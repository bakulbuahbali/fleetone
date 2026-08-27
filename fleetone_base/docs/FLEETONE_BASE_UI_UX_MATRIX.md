# FleetOne Base — UI/UX Matrix Per Model

| Model / extension | User-facing? | Form | List | Search | Buttons / workflow | UI decision |
|---|---:|---:|---:|---:|---|---|
| `fleetone.class.code` | Yes | Yes | Yes | Yes | Replace & Delete | Professional master |
| `fleetone.cost.code` | Yes | Yes | Yes | Yes | Replace & Delete | Professional master |
| `fleetone.department` | Yes | Yes | Yes | Yes | Replace & Delete | Professional master |
| `fleetone.highway.tax.code` | Yes | Yes | Yes | Yes | **Create Monthly Rates**, Monthly Rates smart button, Replace & Delete | FleetWise parity action |
| `fleetone.highway.tax.monthly.rate` | Yes, related | Yes | Yes | Yes | maintained from parent | Protected schedule |
| `fleetone.location` | Yes | Yes | Yes | Yes | Replace & Delete | Professional master |
| `fleetone.pm.group` | Yes | Yes | Yes | Yes | Replace & Delete | Professional master |
| `fleetone.price.level` | Yes | Yes | Yes | Yes | Replace & Delete | Professional master |
| `fleetone.tax.code` | Yes | Yes | Yes | Yes | Replace & Delete | Professional master |
| `fleetone.terms.code` | Yes | Yes | Yes | Yes | Replace & Delete | Professional master |
| `fleetone.unit.status` | Yes | Yes | Yes | Yes | Replace & Delete | Professional master |
| `fleet.vehicle` | Yes | inherited | inherited | inherited | reuses Odoo Fleet's real `state_id` statusbar and smart buttons | Adds Base Unit Master tabs/columns/search; no duplicate vehicle master |
| `res.partner` | Yes | inherited | standard | standard + fields usable by Odoo | none required | FleetOne role/default tab |
| `res.company` | Admin | inherited | standard | standard | none required | FleetOne System Control page |
| `res.config.settings` | Admin | Yes/inherited | n/a | n/a | **Open FleetOne Sequences** body button | FleetOne settings app |
| `fleetone.audit.log` | Audit | Yes read-only | Yes | Yes | no mutating buttons | Immutable audit evidence |
| `fleetone.global.wizard` | Manager | modal | n/a | n/a | Run | Bounded mass maintenance |
| `fleetone.master.merge.wizard` | Manager | modal | n/a | n/a | Replace & Delete | Controlled destructive workflow |
| Base abstract mixins | No | n/a | n/a | n/a | API hooks only | No decorative UI |
| `fleetone.mail.thread.mixin` | No | n/a | n/a | n/a | API hooks only | No direct browse action |

Search/list requirements are mandatory for the ten independently browsed master models. A custom statusbar is intentionally **not** added to simple code masters because they have no real workflow state.
