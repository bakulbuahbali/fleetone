

# FleetOne Driver — UI/UX Matrix Per Model

| Model / extension | User-facing | Form | List | Search | Actions | UI decision |
|---|---|---|---|---|---|---|
| `fleetone.driver` | Yes | Yes | Yes | Yes | Real statusbar; Activate/Reinstate; leave/suspend/terminate wizards; Units/HR/Contact/Notes/History/Audit smart buttons; Sync body button; Notes/History row buttons | Primary Driver workspace |
| `fleetone.driver.note` | Yes | Yes | Yes | Yes | Open Driver; attachment control | Unlimited structured notes |
| `fleetone.driver.status.history` | Yes, audit | Yes read-only | Yes read-only | Yes | Open Driver; immutable | Lifecycle evidence |
| `fleetone.driver.status.wizard` | Modal | Wizard | n/a | n/a | Confirm Status Change | Reason/effective-date capture |
| `hr.employee` extension | Yes | Inherited | Native | Inherited search | Create/Open/Sync Driver profile | HR bridge |
| `res.partner` extension | Yes | Inherited | Native | Native | FleetOne Driver smart button / explicit Open-Create | Contact bridge |
| `fleet.vehicle` extension | Yes | Inherited | Inherited | Inherited | Driver/Assignments smart buttons; Driver tab | Canonical Unit integration |
| `fleetone.driver.rule.helper` | No | n/a | n/a | n/a | API only | No decorative UI |

Search/list requirements apply to every independently browsed Driver-owned persistent model. Native Odoo models are extended rather than duplicated.



