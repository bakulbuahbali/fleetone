# FleetOne Compliance — FleetWise Version 6 Parity

FleetWise Version 6 exposes operational compliance signals across several areas:
Employee licenses/certifications and expiration review, Unit licenses/permits,
Preventive Maintenance due work, Repair/inspection history, Insurance information
and a centralized Reminders concept. FleetOne #34 adapts those signals into a
cross-domain governance layer while keeping each source record in its named owner.

| FleetWise functional direction | FleetOne Compliance #34 adaptation | Status |
|---|---|---|
| Employee licenses/certifications and expiration review | Consume Driver qualification aggregate; support additional HR Employee-target governance Tasks | OWNER-SAFE IMPLEMENTED |
| Unit License & Permit + expiration attention | Consume `fleetone_license` overall/primary status | OWNER-SAFE IMPLEMENTED |
| Unit Insurance context | Consume active/effective primary Insurance Policy | OWNER-SAFE IMPLEMENTED |
| Preventive Maintenance due/overdue | Consume PM due/overdue counts as pass/warning/fail evidence | OWNER-SAFE IMPLEMENTED |
| Repair state / history | Consume open Repair signal and link Compliance Incidents to Repair Orders | OWNER-SAFE IMPLEMENTED |
| Recall / safety attention | Consume open Recall count as blocking evidence | OWNER-SAFE IMPLEMENTED |
| Driver/Unit traffic governance | Consume predecessor Traffic Violation summary; separate Compliance Findings remain governance evidence | OWNER-SAFE IMPLEMENTED |
| Reminders / expiring items | Compliance-owned due review activities/cron; generic enterprise alert orchestration remains #35 | BOUNDED IMPLEMENTED |
| Audit/checklist behavior | Requirement Checklist Items expand into per-check Audit Lines with Pass/Observation/N/A/Fail evidence | ENTERPRISE ADAPTATION |
| Historical proof | Immutable Compliance Events, findings, audit results and reports | ENTERPRISE HARDENING |

FleetOne uses relational Odoo IDs and controlled workflows rather than copying legacy
desktop key-cascade behavior. It does not recreate source-domain tables merely to
match the layout of the older application.

