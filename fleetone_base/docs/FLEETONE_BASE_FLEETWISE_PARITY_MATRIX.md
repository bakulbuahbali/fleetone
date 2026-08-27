# FleetOne Base — FleetWise Version 6 Parity Matrix

| FleetWise V6 target | Base implementation | Status |
|---|---|---|
| Common browse/search behavior (pp. 9–16) | Odoo 19 form/list/search actions, code/name lookup, active/archive filters, business filters and group-bys | IMPLEMENTED IN ODOO STYLE |
| Class Code (pp. 18–19) | `fleetone.class.code` with class type/default PM/GVW/axle foundation | IMPLEMENTED |
| Cost Code (p. 20) | `fleetone.cost.code` with maintenance categories and accounting/analytic bridge fields | IMPLEMENTED |
| Department (p. 21) | `fleetone.department` with type/manager/cost center and Unit link | IMPLEMENTED |
| Highway Tax (pp. 21–22) | tax type/jurisdiction/logging/full-year July rate, real **Create Monthly Rates** proration, monthly rate smart button and schedule | IMPLEMENTED |
| Location (pp. 22–23) | `fleetone.location` with operational/location semantics | IMPLEMENTED |
| PM Group (pp. 26–28) | Base PM group template foundation retained; later Unit PM transaction engine remains downstream | FOUNDATION IMPLEMENTED |
| Price Level (p. 28) | labor rate / parts markup master | IMPLEMENTED |
| Tax Code (p. 30) | FleetOne rate/reference semantics plus Odoo accounting bridge fields | IMPLEMENTED |
| Terms Code (p. 31) | due days/discount/grace semantics plus optional Odoo payment-term link | IMPLEMENTED |
| Unit Status (p. 32) | status category, PM-active, operational/assignment flags; supports retaining sold units for history | IMPLEMENTED |
| Unit Master (pp. 41–48) | `fleet.vehicle` extended as the single FleetOne Unit master with Base-owned identity, class/status, organization, PM/defaults, specs, meters/fuel hooks, highway tax, acquisition/disposal, insurance/warranty, UDF and notes | BASE SCOPE IMPLEMENTED |
| System Control (p. 123 onward) | `res.company` + `res.config.settings` company defaults, buffers, validation and numbering controls | BASE SCOPE IMPLEMENTED |
| Delete master code replacement behavior | Manager-only Replace & Delete wizard moves references before delete | IMPLEMENTED / HARDENED |

FleetWise transaction modules not owned by Base—repair orders, inventory, fuel/fluid posting, PM transactions, vendor transactions, licenses, tracker, trip/payroll, reporting, etc.—remain for their named later FleetOne addons. Base provides stable hooks without hard dependencies on them.
