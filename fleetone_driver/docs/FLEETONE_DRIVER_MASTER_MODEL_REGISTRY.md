

# FleetOne Driver — Master Model Registry

Original active identities are reconciled before implementation. A model is never silently removed just because another architecture looks cleaner.

| Model / extension | Kind | Decision | Named owner | Rationale |
|---|---|---|---|---|
| `fleetone.driver` | `persistent` | **KEEP_AND_HARDEN** | `fleetone_driver` | Canonical FleetOne Employee/Driver Master; identity, role, status, emergency data, notes, current Unit navigation. |
| `fleetone.driver.rule.helper` | `abstract` | **KEEP_AND_HARDEN** | `fleetone_driver` | Reusable non-persistent helper contract preserved in full. |
| `hr.employee` | `extension` | **KEEP_AND_HARDEN** | `fleetone_driver` | HR bridge; original fields/methods preserved; no second HR employee master. |
| `res.partner` | `extension` | **KEEP_AND_HARDEN** | `fleetone_driver` | Contact bridge for Odoo Fleet native driver_id; explicit creation/rebind controls. |
| `fleet.vehicle` | `extension` | **KEEP_AND_HARDEN** | `fleetone_driver` | Current driver bridge on canonical Unit Master; detailed assignment history remains downstream. |
| `fleetone.mail.thread.mixin` | `abstract` | **MOVE_TO_NAMED_OWNER** | `fleetone_base` | Original active driver source already comments this import as moved to Base; Base is canonical owner. |
| `fleetone.driver.license` | `persistent` | **MOVE_TO_NAMED_OWNER** | `fleetone_license_cert` | Next addon already defines the same driver-license identity; prevents duplicate owner. |
| `fleetone.driver.medical` | `persistent` | **DEFER_WITH_CONTRACT** | `fleetone_license_cert` | FleetWise treats physical/drug-screen evidence as certification; preserve original contract for addon #8 reconciliation. |
| `fleetone.driver.training` | `persistent` | **DEFER_WITH_CONTRACT** | `fleetone_license_cert` | Training/certification evidence belongs with license/certification; preserve original contract for addon #8 reconciliation. |
| `fleetone.driver.document.type` | `persistent` | **DEFER_WITH_CONTRACT** | `fleetone_documents` | Digital document type engine belongs to addon #10. |
| `fleetone.driver.document` | `persistent` | **DEFER_WITH_CONTRACT** | `fleetone_documents` | Digital driver document engine belongs to addon #10. |
| `fleetone.driver.assignment` | `persistent` | **DEFER_WITH_CONTRACT** | `fleetone_assignment` | Historical/controlled Unit–Driver assignment engine belongs to addon #26. |
| `fleetone.driver.time` | `persistent` | **DEFER_WITH_CONTRACT** | `fleetone_payroll_time` | Payroll/time-tracker transaction engine belongs to addon #28. |
| `fleetone.driver.violation` | `persistent` | **MOVE_TO_NAMED_OWNER** | `fleetone_violation` | Addon #29 already owns the same violation identity. |
| `fleetone.driver.violation.line` | `persistent` | **MOVE_TO_NAMED_OWNER** | `fleetone_violation` | Violation detail is inseparable from addon #29 violation engine. |

## Justified Driver-owned additions

- `fleetone.driver.note` — structured unlimited dated notes so prior notes are not overwritten.
- `fleetone.driver.status.history` — immutable lifecycle evidence for controlled employment/operational status changes.
- `fleetone.driver.status.wizard` — transient manager workflow capturing effective date and reason for leave/suspension/termination.

These additions do not replace any original identity. They harden the Employee Master capability without stealing ownership from later transaction addons.

## Dependency consequence

`fleetone_driver` does **not** depend on `fleetone_license_cert`, `fleetone_documents`, `fleetone_assignment`, `fleetone_payroll_time`, or `fleetone_violation`. Those later addons depend forward on Driver when their turn is built.



