
# FleetOne Assignment — Odoo 19 Community

`fleetone_assignment` is addon #26 in the FleetOne development order. It owns
the controlled operational history that connects the canonical FleetOne Unit
(`fleet.vehicle`) with the canonical FleetOne Driver (`fleetone.driver`) over
time. It does **not** create a second Vehicle, Driver, HR, Tracker, License, or
Tool master.

## Business scope

The addon provides:

- assignment headers with customer/partner, department, location, responsible
  user, planned/actual dates, SLA and optional operational billing reference;
- controlled workflow **Draft → Approved → Active → On Hold → Done**, with
  Cancelled as a governed terminal path;
- unlimited Unit–Driver lines per assignment, with overlap validation,
  eligibility/compliance validation and same-company enforcement;
- immutable assignment-event history and dedicated Unit–Driver period history;
- deterministic quick-assignment, reassign and close/handover wizards;
- FleetOne Driver predecessor compatibility through the exact
  `fleetone.driver.assignment` model that Driver addon #7 already probes,
  preserving all **15 published fields and 9 published methods**;
- Unit, Driver, HR Employee, Partner and Tracker smart navigation;
- list/form/search/kanban/calendar/pivot/graph operational UI;
- printable Assignment / Handover document;
- multi-company security and backend workflow authorization;
- daily SLA review activities.

## FleetWise direction

FleetWise Version 6 treats Employee/Driver and Unit as stable master identities
and uses assignment relationships to connect operational people and equipment.
FleetOne adapts that intent to Odoo Many2one identities and immutable period
history rather than copying legacy key-based behavior.

FleetWise Tool Assignment is intentionally **not** pulled backward into this
addon. Tool Inventory / Tool Assignment remain owned by later FleetOne addons
#30/#31. The active legacy Assignment design document's tool intent is preserved
as a named downstream contract, not implemented with a reverse dependency.

## Odoo 19 hardening

- every legacy `_sql_constraints` pattern is forbidden; database constraints use
  `models.Constraint`;
- PostgreSQL identifiers are kept below the 63-byte limit;
- no unsafe ORM/Python multiple inheritance;
- Odoo 19 `<list>` and direct `invisible` / `readonly` expressions are used;
- search-view group containers are plain `<group>`;
- workflow state fields cannot be changed by RPC/import outside protected
  model actions;
- direct current-Driver switch/clear remains compatible with Driver #7 while an
  Active controlled Assignment cannot be bypassed from Unit Master or period
  actions;
- immutable history uses a module-private non-serializable object token;
- no public controller route and no arbitrary domain `safe_eval` engine.

## Source boundary

The authoritative source baseline is the user-supplied current FleetOne export,
excluding every file whose **basename starts with a digit**. The original active
Assignment addon was mostly scaffold/design material, but its tracker bridge,
legacy ACL ID and documented model/workflow intent are explicitly reconciled.

See the Guardrail, Structural Inventory, Feature Preservation Matrix, UI/UX
Matrix, FleetWise Parity Matrix, Security Matrix and Runtime Testing documents.

## Validation boundary

This package is source/static validated. ChatGPT has **not** executed the
package inside the user's Windows Odoo 19 service/database, so install, upgrade,
permission and workflow runtime acceptance remain separate gates.


## Driver #7 handoff completion

Addon #26 is the named owner of the detailed Unit–Driver history that Driver #7
explicitly deferred. Version 19.0.2.0.2 therefore keeps the predecessor's
public `fleetone.driver.assignment` contract intact rather than creating a
replacement model. The original 15 fields and 9 methods are guarded by static
validation and prepared runtime tests. Assignment-specific provenance is
additive.

The current-Driver bridge is also completed transactionally: Driver selection
opens/reuses a period, Driver switch closes the previous period, Driver clear
closes the open bridge period, and controlled Assignment periods can only be
changed through Reassign/Close.


## Windows runtime repair history

The first Windows activation attempt on Odoo 19.0.20251214 reached XML view
validation and exposed one inline One2many field mismatch in
`views/assignment_views.xml`: the Unit / Driver Period child list rendered
`status`, while the canonical `fleetone.driver.assignment` contract publishes
`state`. Version 19.0.2.0.2 changes that child column to `state`, preserves the
predecessor API, and adds a static inline-relational-view contract gate. Runtime
acceptance remains pending until the corrected package is activated again.

