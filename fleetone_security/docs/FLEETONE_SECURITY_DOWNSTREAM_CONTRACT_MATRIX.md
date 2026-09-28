
# FleetOne Security — Downstream Contract Matrix

`fleetone_security` is addon #2. It may depend only on Odoo modules plus `fleetone_base`. It must not depend on any later FleetOne addon.

| Consumer / owner | Security contract exposed | Direction |
|---|---|---|
| `fleetone_base` | canonical FleetOne categories/groups, Department and Location master references | predecessor dependency |
| all later FleetOne addons | use explicit FleetOne/Odoo groups, ACLs, rules, and method checks | downstream consumes Security |
| later company-scoped records | may consume role company IDs via `get_effective_scope()` | downstream only |
| later Department-scoped records | may consume `department_ids` from `get_effective_scope()` | downstream only |
| later Location-scoped records | may consume `location_ids` from `get_effective_scope()` | downstream only |
| vehicle-domain addons | may call vehicle clearance helper where business-defined | downstream only |
| reporting/compliance | may read access-review/audit evidence with appropriate groups | downstream only |
| authentication extensions | standard Odoo auth modules remain owner | compatibility, not ownership transfer |
| Core247 | no runtime/source dependency | NOT APPLICABLE / FORBIDDEN in standalone build |

Security does not create dynamic ACL engines for unknown later models. Each later addon remains responsible for explicit ACL/rule definitions on the models it owns.

