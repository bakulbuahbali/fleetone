# FleetOne Alerts — FleetWise Version 6 Parity

FleetWise Version 6 exposes a centralized Reminders/System Control concept and source
signals such as PM/Tickler due work and expiring Unit/Employee licensing. FleetOne #35
turns that direction into an Odoo-native cross-domain alert orchestration layer while
keeping every source record in its completed owner addon.

| FleetWise / FleetOne functional direction | Alerts #35 adaptation | Status |
|---|---|---|
| Central reminders | Alert Center + scheduled explicit rules | IMPLEMENTED |
| PM due / overdue | Reads `fleetone.vehicle.pm.schedule` due/data-quality signals | OWNER-SAFE |
| Tickler due / escalation | Reads Tickler computed status/due date | OWNER-SAFE |
| Unit License / Permit expiry | Reads License owner attention/expiry fields | OWNER-SAFE |
| Employee/Driver license & certification expiry | Reads License Cert owner compliance/expiry fields | OWNER-SAFE |
| Operational exceptions | Fuel/Fluid/Meter validation + Tracker candidate adapters | ENTERPRISE EXTENSION |
| Safety/service attention | Repair waiting/stale, Recall overdue, Tire condition | ENTERPRISE EXTENSION |
| Governance attention | Contract, Insurance, Compliance Task/Finding/Incident and formal Certificate-expiry adapters | ENTERPRISE EXTENSION |
| Reminder recipients | Responsible user + explicit subscription rules | ODOO 19 ADAPTATION |
| Reminder recurrence | Per-rule cooldown / deduplication | ODOO 19 ADAPTATION |
| User acknowledgement | Protected Acknowledge/Resolve/Dismiss lifecycle | ENTERPRISE HARDENING |
| Evidence of notifications | Immutable Delivery + Execution records | ENTERPRISE HARDENING |
| Daily review | Auditable Digest snapshots | ENTERPRISE HARDENING |
| Later reporting/dashboard | Stable Alert models for #36/#37; no reverse dependency | DEFERRED WITH CONTRACT |

The goal is business parity and modern governance, not a pixel copy of the legacy
desktop reminder window.

