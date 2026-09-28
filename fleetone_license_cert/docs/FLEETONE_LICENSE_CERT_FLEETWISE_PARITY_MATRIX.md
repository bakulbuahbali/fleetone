# FleetOne License & Certification — FleetWise V6 Parity Matrix

| FleetWise Employee License / Certification intent | FleetOne implementation |
|---|---|
| Employee may have unlimited licenses and certifications | One2many Driver/Employee registers for unlimited `fleetone.driver.license` and `fleetone.driver.certification` records. |
| Driver's license is a typical license record | `fleetone.driver.license` with License Type, number/reference, issuing authority, dates, expiry, renewal and document evidence. |
| Certifications include physicals and drug screens | General certification categories plus explicit `fleetone.driver.medical` for DOT Physical, Drug Screen and fit-for-duty evidence. |
| Certification/training evidence can be retained historically | Driver Certification and Driver Training are persistent historical evidence with controlled states and archive policy. |
| Employee Master remains the employee identity | `fleetone.driver` from addon #7 remains canonical; HR Employee and Contact are bridges, not duplicate employee masters. |
| Traffic Violations are a separate form/domain | Not implemented here; named owner remains `fleetone_violation` #29. |
| Payroll and Time Tracker are separate employee functions | Not implemented here; Time bridge is deferred to `fleetone_payroll_time` #28 without reverse dependency. |
| Vehicle licensing is separate from Employee licensing | Original addon #8 vehicle license/permit code is moved explicitly to `fleetone_license` #9. |

The Odoo implementation modernizes the original form into workflow, compliance, search/filtering, evidence and audit behavior without collapsing later published domains into addon #8.

