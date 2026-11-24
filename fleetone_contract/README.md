
# FleetOne Contract — Odoo 19 Community

`fleetone_contract` is addon **#32** in the authoritative FleetOne development
order. It owns enterprise operational contracts, rental/lease coverage, service
agreements, FleetWise Contract Code usage, SLA/commercial terms, renewal/expiry
control and cross-module contract evidence.

It reuses canonical predecessor models. It does not create a second Unit,
Partner, Vendor, Tracker, Assignment, Trip, Repair, Tool, Purchase or accounting
engine.

## Enterprise scope

- protected lifecycle **Draft → Active ↔ On Hold → Expired / Closed / Cancelled**;
- Contract Type, display Stage, Scope/Commercial Line, time-bounded Unit Coverage
  and immutable Contract Event evidence;
- FleetWise Contract Code parity on canonical `fleet.vehicle` through a Primary
  Contract coverage row;
- fixed/hour/day/week/month/mile/km/unit/custom commercial bases, minimum/
  maximum, included quantity, overage, discount, SLA and penalties;
- predecessor-owned `fleetone.vendor.contract` bridge through
  `master_contract_id`, without replacing addon #3 ownership;
- exact preservation of the active Tracker Contract bridge plus formal Contract
  matching;
- Contract references on Assignment, Trip, Repair Order, Tool Assignment and
  Purchase Order; Tool Kit obligation navigation;
- renewal, close/cancel and mass Unit assignment wizards;
- notice/expiry activities and daily cron;
- Search/List/Form/Kanban/Calendar/Pivot/Graph where operationally useful;
- QWeb Contract Summary and Closure/Handover reports;
- Viewer/User/Auditor/Manager/Administrator security with backend guards.

## Odoo 19 hardening

Legacy `_sql_constraints` is forbidden; `models.Constraint` is used. Odoo 19
`<list>` view grammar, plain Search `<group>`, explicit/short M2M relations,
63-byte PostgreSQL identifier safety, backend lifecycle authorization and
immutable evidence are hard gates. Digit-prefixed basenames are forbidden from
the corrected package.

## Runtime boundary

Static/source validation is not an Odoo runtime PASS. Fresh install, upgrade,
ACL/rule behavior, inherited-view compilation, report rendering, cron and
workflow acceptance must still be executed in the target Windows Odoo 19
runtime.

