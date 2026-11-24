



# FleetOne Trip — Stable Downstream Contracts

Addon #27 exposes `fleetone.trip`, its stops/manifest/inspection/expense/event
records and stable predecessor provenance. It never depends on later addons.

Expected downstream consumers include Payroll Time #28 (actual trip duration),
Violation #29 (Trip/Driver/Unit context), Contract/Insurance/Compliance #32–#34,
Alerts #35, Reporting/Dashboard #36/#37, Integration #38, Mobile #39 and AI #40.
Those addons may reference Trip IDs/evidence without redefining Trip ownership.

Stock Picking mass assignment, accounting posting, portal/API, mobile execution,
map providers and XLSX are intentionally not executable contracts in #27.




