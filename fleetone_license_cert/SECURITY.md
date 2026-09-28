# FleetOne License & Certification — Security

Roles are layered under one FleetOne License & Certification privilege:

- **User** — read own Driver evidence.
- **Officer** — company-scoped maintenance and controlled workflow actions.
- **Auditor** — company-scoped read-only compliance evidence.
- **Manager** — reference master governance, cancellation and archive policy.

Workflow state changes are protected in Python. The module does not trust a serializable boolean context flag; it uses a private in-process capability object for internal lifecycle writes. Hiding a button is therefore not the security boundary.

Operational records are company scoped. A base User rule is self-only; Officer/Auditor rules add allowed-company scope. Manager inherits those authorized scopes. Delete ACL is deliberately not granted for historical compliance evidence.

