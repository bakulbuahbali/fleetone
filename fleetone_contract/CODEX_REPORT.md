
# FleetOne Contract — Direct Full Corrected Build Report

## Identity

- Project: FleetOne standalone
- Addon: `fleetone_contract` (#32)
- Target: Odoo 19 Community
- Version: `19.0.2.0.0`
- Authoritative baseline: latest supplied FleetOne composite, excluding every basename beginning with a digit
- Functional blueprint: FleetWise Documentation Version 6
- Direct Full Addon Build: YES
- Codex executed by ChatGPT for this build: NO

## Architecture / ownership

`fleetone_contract` owns the enterprise Contract portfolio and commercial/SLA
governance layer. Addon #3 retains `fleetone.vendor.contract`; addon #11 retains
Tracker Rate/History; #18 Purchase retains purchasing ownership; #22 Repair,
#26 Assignment, #27 Trip and #31 Tool retain their respective workflows. #32
adds bounded, owner-safe contract references and validation.

The active Tracker Contract bridge contract is preserved: six bridge fields,
its compute/constraint/preparation/action methods, and the original payload key
set remain available. Formal Contract matching is additive.

## Enterprise implementation

- Draft → Active ↔ On Hold → Expired / Closed / Cancelled lifecycle;
- Contract Type, Stage, Scope/Commercial Line, Unit Coverage and immutable Event;
- FleetWise Contract Code on Unit through Primary Contract coverage;
- renewal chains, notice windows, expiry activities, close/cancel/renew/mass-assign wizards;
- commercial basis/rate/allowance/overage/discount/SLA/penalty terms;
- Vendor Contract, Tracker, Assignment, Trip, Repair, Tool and Purchase integrations;
- professional UI, reports, multi-company security and backend guards;
- Odoo 19/PostgreSQL/source/predecessor/negative-mutation hardening.

## Runtime boundary

No Windows Odoo runtime is claimed here. Registry/schema/view/security/report/
cron/workflow acceptance remains a separate real-runtime gate.

## Final deterministic source evidence

- Source/static validation: **PASS**
- Corrected addon files: **71** before final source evidence refresh
- Python files parsed: **33**
- XML files parsed: **19**
- CSV files parsed: **1**
- Owned persistent models: **6**
- Owned transient models: **3**
- Odoo 19 `models.Constraint`: **6**
- Dedicated Search View models: **6/6**
- Object/action buttons discovered: **59**
- Inline relational containers checked: **3**, child fields checked: **20**
- XML IDs: **85**
- Prepared runtime test methods: **30**
- Tracker bridge fields preserved: **6/6**
- Tracker bridge methods preserved: **4/4**
- Tracker original payload keys preserved: **15/15**
- Latest composite predecessor assertions: **55 PASS**
- Negative mutation classes: **12/12 PASS**
- Legacy `_sql_constraints`: **0**
- Digit-prefixed packaged basenames: **0**
- Later-addon dependencies: **0**
- Core247 dependencies: **0**

Static evidence remains separate from Windows Odoo runtime acceptance.

