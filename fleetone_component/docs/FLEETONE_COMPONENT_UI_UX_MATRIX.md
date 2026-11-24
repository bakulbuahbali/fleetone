# FleetOne Component — UI/UX Matrix Per Model

| Model / extension | User-facing | Form | List | Search | Enterprise operations |
|---|---:|---:|---:|---:|---|
| `fleetone.component.category` | Yes | Yes | Yes | Yes | hierarchy, child/template navigation |
| `fleetone.component.brand` | Yes | Yes | Yes | Yes | model/template/registry smart navigation, kanban |
| `fleetone.component.model` | Yes | Yes | Yes | Yes | template/registry navigation |
| `fleetone.component.template` | Yes | Yes | Yes | Yes | component-code policy, registry/event/document navigation |
| `fleetone.component.registry` | Yes | **Yes** | **Yes** | **Yes** | lifecycle statusbar; Receive/Install/Remove/Replace/Scrap; Events/Readings/Documents/Unit smart buttons; body reading action; One2many row Open buttons |
| `fleetone.component.event` | Yes | Yes | Yes | Yes | immutable evidence after create; analysis views |
| `fleetone.component.warranty` | Yes | Yes | Yes | Yes | policy configuration and reminder behavior |
| `fleetone.component.meter` | Yes | Yes | Yes | Yes | historical reading evidence; Registry/Unit navigation; analysis |
| `fleetone.component.attachment` | Yes | Yes | Yes | Yes | `ir.attachment` open/navigation; analysis |
| `fleet.vehicle` | Yes inherited | Yes inherited | Yes inherited | Yes inherited | five component smart buttons; derived primary components; installed-component row Open button |
| `res.config.settings` | Admin inherited | Yes | n/a | n/a | FleetOne Component settings block |
| `stock.move` | Standard Odoo inherited | Standard | Standard | Standard | bounded component evidence bridge; no new inventory workflow |
| `maintenance.request` | Standard Odoo inherited | Standard | Standard | Standard | bounded component evidence bridge; no FleetOne Repair engine |
| `fleetone.vehicle.component.type` | Compatibility/API | no independent menu | n/a | n/a | canonical-template bridge only |
| `fleetone.vehicle.component` | Compatibility/API | no independent menu | n/a | n/a | canonical-registry bridge only |
| Lifecycle wizards | Modal | Yes | n/a | n/a | Install, Remove, Replace confirmation/data capture |

Every independently browsed Component persistent model has a useful search view and enterprise list/form coverage. Compatibility façades intentionally do not create parallel menus or a second source of truth.




