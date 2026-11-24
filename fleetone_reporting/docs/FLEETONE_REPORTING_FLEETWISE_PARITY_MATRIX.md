
# FleetOne Reporting — FleetWise Parity Matrix

FleetWise V6 repeatedly treats historical facts as reportable evidence: retired/sold Units remain available so repair history and costs can still be reported, and Tire Manufacturer/Definition codes support Tire Analysis comparisons. FleetOne Reporting keeps those principles while using current Odoo/FleetOne owners.

| FleetWise reporting principle | FleetOne Reporting implementation |
|---|---|
| Historical Unit/repair/cost facts remain reportable | Maintenance History and Cost Analytics adapters read historical owner records; Reporting does not delete or rewrite owner history |
| Tire Analysis by manufacturer/definition and life | Tire adapter carries manufacturer/definition category, distance, condition, lifecycle cost, retread/flat cost, and estimated remaining life |
| Fleet-wide reports use company identity/context | Every run/snapshot is company-scoped and QWeb uses the run company |
| Operational lists plus analysis | Search/List/Form plus Pivot/Graph and PDF/CSV output |
| Due/exception reporting | PM, Tickler, License, Insurance, Compliance, Alert, Tool, and Fuel adapters flag exceptions |
| Cost and utilization analysis | Cost Analytics, Repair/Maintenance, Fuel/Fluid, Tire, Trip, Payroll, Tracker Revenue adapters expose normalized measures |


