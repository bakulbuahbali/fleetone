# Report Readiness Matrix

Current source baseline contains 33 governed catalog codes: cost_analytics, unit_overview, component, driver_overview, vehicle_license, driver_credential, documents, tracker_revenue, meter_history, inventory, fluid, fuel, transfer, supplies, purchase, tire, pm_due, tickler, repair, workshop, maintenance, recall, assignment, trip, payroll_productivity, violation, tool, vendor, contract, insurance_policy, insurance_claim, compliance, alerts.

`fleetone_demo` must create source facts first. Runtime report acceptance must use the Reporting owner route (`action_run_report` / run `action_execute`) and exact returned/run relation evidence. Direct protected report-line creation is forbidden. Baseline count/codes are compatibility contracts, not eternal constants.







