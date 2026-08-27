# FleetOne Violation — Model Ownership

Addon #29 owns nine persistent models: Category, Code, Stage, Driver Violation, Driver Violation Line, Appeal, Settlement, Point Ledger, and Audit Event. It owns four transient workflow wizards: Appeal, Settlement, Bulk Action, and Reassign.

`fleetone.driver.violation` and `fleetone.driver.violation.line` are not new competing identities: Driver #7 explicitly moved them to the named owner `fleetone_violation`, so #29 reclaims the same API contracts.

Driver, HR Employee, Unit, Assignment, Trip, Payroll Period and Tracker Unit are extensions only. Their existing master and lifecycle models remain authoritative.

Explicit non-ownership: accounting moves/invoices, salary or payroll posting, insurance, compliance aggregation, alerts, reporting/dashboard, integration/mobile, tools, and AI remain outside #29.
