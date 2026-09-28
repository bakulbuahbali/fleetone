
# FleetOne Security — UI/UX Matrix

| Model / extension | List | Form | Search | Statusbar | Action button | Smart button | Body/O2M button | Decision |
|---|---|---|---|---|---|---|---|---|
| `fleetone.security.role` | YES | YES | YES | N/A | Sync Matrix, Sync Assigned Users | Assigned Users | Matrix O2M editable | Configuration entity, no fake workflow state |
| `fleetone.security.role.line` | YES | YES | YES | N/A | N/A | N/A | N/A | Independently browsable matrix line |
| `fleetone.security.access.review` | YES | YES | YES | YES | Prepare, Start, Complete, Cancel, Reset | Review Lines | Review-line row actions | Real workflow owns statusbar |
| `fleetone.security.access.review.line` | YES | YES | YES | YES | No Change, Needs Change, Apply Recommended Roles | N/A | Same actions usable from parent O2M | Real per-user review status |
| `fleetone.security.audit.log` | YES | YES read-only | YES | N/A | N/A | N/A | N/A | Immutable evidence; no decorative actions |
| `res.users` | standard Odoo | inherited | standard Odoo | standard Odoo | lock/unlock/review policy actions | FleetOne Roles | N/A | Extend canonical Odoo user UI |
| `res.company` | standard Odoo | inherited | standard Odoo | N/A | lockdown/policy review | N/A | N/A | Company-wide security policy under Settings authority |
| `res.partner` | standard Odoo | inherited | standard Odoo | N/A | KYC/portal policy body buttons | N/A | N/A | Preserve original partner security metadata |
| `fleet.vehicle` | inherited standard list | inherited standard form | inherited standard search | existing Odoo Fleet statusbar | N/A | N/A | N/A | Security tab/filters; no duplicate lifecycle statusbar |
| vehicle service/contract logs | standard Odoo | standard Odoo | standard Odoo | standard Odoo | N/A | N/A | N/A | Audit occurs backend-side; no unnecessary UI clutter |

Search views contain operational fields, filters, and group-bys for every independently browsed FleetOne Security model.

