# FleetOne Workshop — FleetWise V6 Parity / Adaptation

| FleetWise / predecessor target | Workshop adaptation | Status |
|---|---|---|
| Repair Orders are the maintenance transaction authority | Reuse `fleetone.repair.order`; no parallel Workshop RO | OWNER-SAFE |
| Repair Code jobs are unlimited per RO | Schedule canonical `fleetone.repair.job` into assignments | IMPLEMENTED |
| Mechanics identify who performed maintenance | Canonical `fleetone.driver` mechanic on Workshop Assignment | IMPLEMENTED |
| Mechanic RO Billing Rate auto-defaults labor cost | Approved Workshop Time creates canonical Repair Labor using `ro_billing_rate` | IMPLEMENTED |
| Labor time supports productivity analysis | Approved actual hours are captured by mechanic/job; future Payroll comparison remains #28 | IMPLEMENTED / BOUNDED |
| Parts belong to the selected Repair Code | Workshop Part Request line targets canonical Repair Job and creates canonical Repair Part | IMPLEMENTED |
| Physical part issue/return is stock evidence | Delegated to Repair + Odoo Stock; no `stock.quant` mutation | OWNER-SAFE |
| Inside repair uses a repair location / parts source | Workshop Site maps to Fleet Location; Part Request uses explicit internal source | IMPLEMENTED |
| Workshop technician capacity | Site/Bay/Shift/Team/Skill, overlap checks, calendar planning | IMPLEMENTED / ENTERPRISE ENHANCEMENT |
| Work execution sign-off | Assignment workflow + approved time + mandatory QA | IMPLEMENTED / ENTERPRISE ENHANCEMENT |
| Repair closure owner services | Workshop completion hands back to Repair Ready-to-Close; Repair close wizard remains authority | IMPLEMENTED |
| Odoo Maintenance compatibility deferred from Vehicle | `maintenance.equipment` / `maintenance.request` legacy contracts restored | IMPLEMENTED |
| Consolidated Maintenance History | Named owner `fleetone_maintenance_history` #24 | DEFERRED WITH CONTRACT |

