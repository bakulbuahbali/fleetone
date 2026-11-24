



# FleetOne Vehicle Security

Security is enforced in backend methods, ACLs and record rules; view visibility is not treated as authorization.

- Standard Odoo `fleet.vehicle` ACLs remain authoritative for the native Fleet record.
- FleetOne Manager is required for vehicle-owned master-field mutation and lifecycle operations.
- Direct write to `fleetone_unit_id` is blocked; Change Unit ID must use the manager-only audited workflow.
- Direct write to controlled lifecycle state is blocked; lifecycle actions perform transitions.
- The unforgeable in-process token prevents RPC/import callers from spoofing privileged lifecycle/identity writes through a serialized context value.
- Vehicle Condition is read-only to ordinary FleetOne users; managers maintain it, administrators may delete it.
- Unit Picture is read-only to ordinary users and maintained by FleetOne Managers.
- Condition records are scoped to allowed companies plus shared records; pictures are company-scoped.
- Security Audit smart-button visibility is restricted to FleetOne Security audit roles and backend access is checked again by the method.

## Managed Unit deletion and archive policy

A `fleet.vehicle` without a FleetOne Unit ID keeps normal Odoo Fleet behavior. Once a Unit ID is assigned, direct unlink is blocked for every interactive role so repair/cost/compliance history cannot lose its Unit identity. A managed Unit must be moved through the controlled Retire or Mark Sold lifecycle before a FleetOne Manager may archive it. Ordinary company reassignment is also blocked because it changes the identity/uniqueness scope and requires a future explicit transfer process.

Key native Odoo Unit Master fields (model, plate, VIN, year/category/color/fuel/transmission and related structural attributes) are manager-controlled on managed FleetOne Units. This is enforced in Python, not only by form visibility.





