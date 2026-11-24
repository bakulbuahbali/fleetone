

# FleetOne Driver — FleetWise V6 Parity Matrix

| FleetWise Employee target | Driver implementation / owner | Source status |
|---|---|---|
| Employee Master basic information | `fleetone.driver`, linked to `hr.employee` and `res.partner` | IMPLEMENTED |
| Employee code used throughout fleet | Stable company-unique Driver Code using FleetOne sequence | IMPLEMENTED |
| Employee assigned to Unit / equipment | Current-driver bridge to canonical `fleet.vehicle.driver_id`; detailed history reserved for `fleetone_assignment` | BASE DRIVER SCOPE IMPLEMENTED |
| Mechanic flag and RO Billing Rate | `is_mechanic`, `ro_billing_rate`, mirrored in HR bridge | IMPLEMENTED |
| Status: employee number, hired, terminated, emergency contact | Driver Master employment/emergency tabs + controlled status lifecycle | IMPLEMENTED / HARDENED |
| Unlimited employee notes | Legacy note retained + `fleetone.driver.note` structured unlimited notes | IMPLEMENTED |
| Unlimited licenses / certifications | Named owner `fleetone_license_cert` #8 | DEFERRED TO NAMED OWNER |
| DOT physicals / drug screens | Named owner `fleetone_license_cert` #8 | DEFERRED TO NAMED OWNER |
| Traffic Violation history | Named owner `fleetone_violation` #29 | DEFERRED TO NAMED OWNER |
| Payroll time for mechanic productivity | Named owner `fleetone_payroll_time` #28; repair-time comparison later requires Repair integration | DEFERRED TO NAMED OWNER |
| Time Tracker for vacation / sick / training | Named owner `fleetone_payroll_time` #28 | DEFERRED TO NAMED OWNER |

FleetWise scope is deliberately distributed across the published 40-addon FleetOne order rather than duplicated inside addon #7.



