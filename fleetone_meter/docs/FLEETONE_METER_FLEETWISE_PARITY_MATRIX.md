# FleetOne Meter — FleetWise Version 6 Parity Matrix

| FleetWise intent | FleetOne Meter implementation | Status |
|---|---|---|
| Unit Meter tracks odometer/hour/other meters associated with a Unit | `fleetone.vehicle.meter` supports odometer, hours, cycles, other and Unit-linked Meter Masters | Implemented |
| Meter replacement uses **Create New Meter** rather than overwriting old meter | `fleetone.wiz.create.new.meter` closes old evidence, marks old Meter replaced, creates new Meter and opening evidence | Implemented |
| Close old meter before changing meter | Replacement workflow posts a final closing reading before lifecycle cutover | Implemented |
| Record date installed and starting reading for new meter | `start_new_date`, `start_new_value`, `device_install_date` retained | Implemented |
| Historical meter readings remain traceable | Posted/Void Reading evidence, Meter replacement record, chatter, native odometer trace | Implemented / hardened |
| Recover/recalculate after out-of-sequence meter evidence | Recalculate wizard re-evaluates validation/deltas for affected date range without mutating physical readings | Implemented |
| Unit-level current meter information remains visible | Unit and Tracker smart buttons/tabs expose primary physical/lifetime readings | Implemented |
| Meter changes should not erase lifetime usage | Continuity Offset creates lifetime/effective reading while retaining physical device value | Enterprise hardening |
| PM continuity after meter replacement | Replacement records `carry_pm_schedules_requested`; actual schedule migration remains #20 owner | Deferred with explicit contract |

The implementation follows FleetWise business intent while adapting it to Odoo's record model, security, and native Fleet odometer coexistence. Runtime parity remains subject to the user's Windows Odoo validation.

