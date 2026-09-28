# FleetOne PM Security

FleetOne PM uses four domain roles: **PM Viewer**, **PM User**, **PM Auditor**, and **PM Manager**. Model ACLs, company record rules, backend authorization, immutable evidence, and process-local capability tokens are authoritative. View `groups`, `readonly`, `invisible`, buttons, and statusbars are usability controls only; they are never treated as the security boundary.

## Role boundary

- **PM Viewer**: read PM schedules, templates, completion evidence and PM analytics within allowed companies.
- **PM User**: operate Unit PM schedules, establish an authorized one-time historical Last Service baseline, and complete PM work through controlled actions/wizards.
- **PM Auditor**: read-only audit visibility.
- **PM Manager**: maintain PM Repair Codes/templates, synchronize Unit schedules, suspend/cancel/reset where allowed, and manage PM configuration.

PM Viewer implies Base Viewer and Meter Viewer so Unit and authoritative Meter evidence can be read. It deliberately does **not** imply Component User. `fleetone.component.category` is exposed through a separate PM-owned read-only supporting ACL and company rule, so PM setup can reference component categories without granting component lifecycle rights. Raw Fuel history is not granted by PM roles; PM reads only posted aggregate evidence needed for Fuel-based interval calculations, and the Fuel smart action independently checks the predecessor Fuel Viewer role.

## Lifecycle protection

Unit/Repair-Code/company identity on `fleetone.vehicle.pm.schedule` cannot be rewritten through ordinary write/import/RPC after creation. Referenced PM Repair Code and PM Group Schedule-line identity is also locked. Schedule state, completion evidence, generated-template linkage, Last Service evidence and historical due snapshots are changed only through controlled business methods.

`fleetone.pm.completion` is immutable evidence. Direct create is protected by a process-local owner token and ordinary write/unlink is rejected. The **Set Last Service Baseline** workflow is deliberately separate from normal completion: it may establish legitimate historical service before the generated schedule start, can be used only once before normal history exists, creates immutable `evidence_type="baseline"` evidence, and cannot be replayed to rewrite history.

## Controlled internal automation

FleetWise requires automatic creation/update of Unit PM Schedules from the PM Group template. That system-owned synchronization uses narrowly scoped internal elevation so creation of a managed Unit does not fail merely because the Unit creator is a Fleet/Base manager without a PM role. The elevated path is guarded by the private PM capability token, validates company/Unit/template scope, never grants the caller additional PM access, never assigns the superuser as PM Owner, and never bypasses PM UI/backend role checks for interactive PM actions.

A separate object-token owner API (`complete_from_owner`) is reserved for a future addon that explicitly depends one-way on `fleetone_pm`. The token cannot be supplied through JSON/RPC context, and this addon contains no executable reference to later Repair/Workshop owners.

## Multi-company and evidence authority

PM transactional records are company scoped. Unit company, PM Group company, Repair Code company, Meter evidence, Component Category support and completion history are validated fail-closed. PM reuses predecessor authorities rather than duplicating them: `fleet.vehicle` for Unit, `fleetone.vehicle.meter.current_effective_value` for lifetime meter continuity, posted `fleetone.fuel.ticket` evidence for Fuel intervals, and `fleetone.component.category` for component/assembly classification.

