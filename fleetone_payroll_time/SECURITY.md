# FleetOne Payroll Time — Security Model

Security is backend-authoritative. UI visibility never substitutes for ACL, record-rule, or method-level authorization.

Roles are Viewer, User, Auditor, Manager, and Administrator. Viewer is read-only and receives only predecessor viewer/read roles needed to navigate evidence. User may enter Draft Payroll Time and operate Draft/Confirmed Time Tracker workflow. Manager validates/closes periods, approves Time Tracker, deletes Draft evidence, and maintains reason codes. Auditor is read-only plus FleetOne audit visibility.

All persistent business records are company-scoped. Shared reason codes allow `company_id = False`; all other business records are restricted to `company_ids`.

Lifecycle/evidence fields are protected in Python. Closed periods, closed-period Time Tracker rows, productivity snapshots, and audit events cannot be mutated through ordinary ORM/RPC calls. Process-local owner tokens are Python object identities and cannot be forged as serialized RPC context values. Narrow `sudo()` is used only for Payroll-owned immutable snapshot/event creation; it is never used to bypass Repair/Workshop/Trip/Assignment authorization.

This addon does not implement public controllers, payroll bank/payment functions, payslips, salary calculation, tax calculation, or accounting posting.

