

# FleetOne Driver Security

## Roles

- **Driver User** — read Driver Master, notes, and lifecycle history.
- **Compliance Officer** — maintain compliance/profile information and add notes, but cannot bypass lifecycle/identity controls.
- **Driver Auditor** — read Driver data and immutable evidence with FleetOne audit privileges.
- **Driver Manager** — lifecycle and identity administration; inherits FleetOne Manager.

All roles are company-scoped by record rules. Core Odoo ACLs remain authoritative for `hr.employee`, `res.partner`, and `fleet.vehicle`.

## Backend controls

`fleetone.driver.state` cannot be written directly. Lifecycle changes pass through controlled methods and create immutable `fleetone.driver.status.history` evidence.

After a driver leaves Draft, Driver Code is stable. Company/identity edits and archive actions require Driver Manager. Direct deletion is limited to unused Draft records; operational or historical driver records are retained.

Lifecycle history is immutable to ordinary ORM users. Notes are separate records so FleetWise-style unlimited notes do not overwrite earlier notes.

The addon never relies on hidden buttons to enforce these rules.



