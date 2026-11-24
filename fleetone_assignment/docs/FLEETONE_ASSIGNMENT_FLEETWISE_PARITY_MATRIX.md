
# FleetOne Assignment — FleetWise Version 6 Parity

FleetWise V6 page 41–42 establishes the Unit as the canonical vehicle/equipment identity and states that a Unit may be assigned to a **department, location and/or employee**. The completed Driver addon already records that the detailed employee-to-Unit assignment history is owned by addon #26. The Odoo implementation therefore turns that relationship into a controlled operational lifecycle instead of overwriting master fields without history.

| FleetWise / predecessor target | Assignment #26 adaptation | Status |
|---|---|---|
| Unit remains canonical vehicle/equipment identity | Reuses `fleet.vehicle`; no duplicate Unit master | IMPLEMENTED OWNER-SAFE |
| Unit can be assigned to employee | Assignment Line links canonical Unit + `fleetone.driver` / HR Employee | IMPLEMENTED |
| Unit Department / Location context | Header and line context reuse Base masters | IMPLEMENTED |
| Current employee/driver on Unit | Synchronizes predecessor Driver current-driver bridge | IMPLEMENTED / HARDENED |
| Detailed historical assignment | Exact `fleetone.driver.assignment` handoff model + immutable Assignment History | IMPLEMENTED |
| Operational reassignment | Controlled close-old/create-new period with reason and handover evidence | ENTERPRISE HARDENING |
| Driver qualification before use | Operational eligibility + License/Certification compliance policy | IMPLEMENTED OWNER-SAFE |
| Avoid simultaneous Unit/Driver use | Planned overlap plus open Unit–Driver-period collision checks | ENTERPRISE HARDENING |
| Browse/search/report behavior | List/Form/Search/Kanban/Calendar/Pivot/Graph + QWeb order/handover | ODOO 19 ADAPTATION |
| Tool Assignment (FleetWise p.114) | Named later owners #30/#31; no reverse dependency from #26 | DEFERRED WITH CONTRACT |
| Trip execution | Named owner #27; Assignment exposes stable Unit/Driver context without implementing Trip | DEFERRED WITH CONTRACT |
| Payroll/time | Named owner #28; operational-rate values here are analysis only | DEFERRED WITH CONTRACT |

The build adapts FleetWise business intent to relational Odoo IDs and auditable workflow; it does not imitate desktop key-cascade behavior or pull later FleetOne domains backward.

