# FleetOne Tracker — FleetWise V6 Parity Matrix

| FleetWise Tracker target | FleetOne implementation | Status |
|---|---|---|
| Tracker Master derives from Unit Master; users do not add Tracker rows directly | one `fleetone.tracker.unit` per FleetOne `fleet.vehicle`, auto provision + post-init sync, create disabled | IMPLEMENTED / HARDENED |
| Location shown in Tracker Master but not changed there | current-location fields protected by backend; Transfer Unit is the mutation workflow | IMPLEMENTED / HARDENED |
| Location type/code identifies where unit is kept | `fleetone.tracker.location` plus type/code/name/partner snapshots | IMPLEMENTED |
| Billing Information and rate data | Tracker Rate + location billing defaults + Tracker Master current billing summary | IMPLEMENTED / EXPANDED |
| Program calculates duration at location | history duration and Tracker Master current duration | IMPLEMENTED |
| “Should Have Earned” while at location | rate engine and `should_have_earned` snapshots | IMPLEMENTED |
| Transfer Unit moves equipment/location | modal `fleetone.transfer.unit.wizard` | IMPLEMENTED |
| Transfer records meter information | optional meter snapshot; real meter engine reserved for #12 | IMPLEMENTED AS SNAPSHOT / NAMED OWNER FOR METER ENGINE |
| Transfer creates Tracker History | old open history is closed and a new open history is created | IMPLEMENTED |
| Tracker History repeats a unit over time in reverse start-date order | history `_order` and list default order are newest-first | IMPLEMENTED |
| Tool Tracker | FleetWise documents it separately after Tracker Module | DEFERRED TO #30/#31 BY PROJECT OWNERSHIP |

FleetOne intentionally uses Odoo-native forms, search views, actions, record rules and chatter
rather than reproducing the legacy desktop UI pixel-for-pixel.

