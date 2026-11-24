



# FleetOne — FleetWise Pages 1–34 Enterprise Development Guardrail

Scope: FleetWise V6 pages 1–34 master-table parity correction on Odoo 19 CE.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0
FleetOne standalone, Odoo 19 CE. Latest supplied FleetOne composite is the implementation authority.
FleetWise V6 pages 1–34 are the functional benchmark. Existing FleetOne ownership must be reused
where semantics match. New models are allowed only when the business concept is genuinely distinct.

## HARD GATE 1 — CODEX BUKAN ARCHITECT
Codex is a bounded implementation worker. It may implement this frozen architecture, but may not
rename ownership, merge distinct concepts, invent replacement architecture, simplify security, or
silently remove requirements.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION
No existing active model, field, method, XML ID, ACL, record rule, menu, report, workflow, bridge,
or downstream contract may be removed merely to make this correction easier. Existing Component
Category is preserved; Assembly Code is added as a distinct concept.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS
Completion means the business contract is present end-to-end: model, field semantics, validation,
security, Search/List/Form, navigation, workflow integration, reporting handoff, and runtime-ready
source. A green parser alone is insufficient.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY
Audit every changed owner and every touched downstream consumer:
fleetone_component, fleetone_vehicle, fleetone_inventory, fleetone_pm, fleetone_repair, fleetone_fuel.
Inventory Python, XML, CSV, menus, reports, security, and dependency direction before claiming done.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE
Use focused files, explicit field names, explicit helper methods, ordinary ORM, stable XML IDs, and
small business methods. Do not hide logic behind dynamic model names, metaprogramming, safe_eval,
opaque expressions, or generated runtime code.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN
Forms must organize identity, business classification, limits, evidence, lifecycle, and guidance.
Use statusbars, smart buttons, form-body actions, One2many actions, ribbons, notebooks, and warnings
only where they carry real operational value.

## HARD GATE 7 — UI/UX MATRIX PER MODEL
Every browsable new business model requires Search/List/Form. Existing models that gain enterprise
fields must expose those fields in a coherent existing or dedicated professional view.

## HARD GATE 8 — SEARCH VIEW WAJIB
Every new browsable model must have a dedicated Search View. Search fields/domains/group-by targets
must reference real searchable fields.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY
List views must surface the operational columns users need to decide what to open next. Use badges,
optional columns, totals, decorations, and row actions only when meaningful.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI
Backend ACLs, record rules, and Python authorization are authoritative. Hiding a button is never
accepted as security. Assembly maintenance is Component-Manager controlled; downstream Repair/PM
security remains owned by those addons.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY
Use models.Constraint, not new legacy _sql_constraints. Keep relation/constraint identifiers short.
No duplicate XML IDs, no model redefinition by accident, no Odoo 19 <tree> views, no unknown fields
in views/domains/group-by, and no dependency from an earlier addon to a later owner.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY
Readable Python first: one responsibility per method, descriptive variable names, normal indentation,
explicit domains, explicit validation messages, and no compressed one-line business workflows.

## HARD GATE 13 — COMMENTS YANG BERGUNA
Comments explain business ownership, provenance, security boundaries, non-obvious compatibility,
or why a design avoids semantic duplication. Comments must not merely repeat the Python syntax.

## HARD GATE 14 — CODEX RETRY LIMIT
For a proven runtime defect family, Codex gets at most TWO bounded correction cycles. Each retry must
start from the earliest exact traceback, correct the whole defect family, and rerun deterministic
gates. No blind repeated patching and no nested Codex.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX
The final matrix must distinguish:
- SOURCE/STATIC READY
- WINDOWS ODOO INSTALL/UPGRADE NOT YET CLAIMED unless runtime evidence exists
- RUNTIME VERIFIED only after actual Odoo execution
- PRODUCTION READY only after role, multi-company, workflow, report, upgrade, and idempotency tests

# Frozen ownership decisions for FleetWise pages 1–34

1. Assembly Code -> NEW `fleetone.assembly.code`, owned by `fleetone_component`.
2. Component Category -> KEEP `fleetone.component.category`; never use it as an Assembly alias.
3. Model Code -> REUSE Odoo `fleet.vehicle.model`; extend with MPG/GPH defaults.
4. Unit efficiency -> REUSE `fleet.vehicle`; Unit values override Vehicle Model defaults.
5. Part Code -> REUSE `fleetone.part`; extend warranty days/distance/hours.
6. Repair Code -> REUSE `fleetone.pm.repair.code`; add `assembly_code_id`.
7. Repair Job -> REUSE `fleetone.repair.job`; carry Assembly independently from Component Category.
8. Fuel Ticket -> REUSE `fleetone.fuel.ticket`; range precedence is Unit -> Model -> Fuel Type -> System.
9. Part replacement warranty -> warning/review behavior, never silent block, with prior repair evidence.

# Runtime acceptance checklist

- Upgrade all six corrected addons in dependency order.
- Open Assembly Search/List/Form and exercise archive/restore with Viewer vs Manager.
- Open Vehicle Models & Efficiency and validate negative/invalid ranges are rejected.
- Apply Model MPG/GPH defaults to a Unit and verify Unit overrides remain explicit.
- Validate Fuel Ticket MPG and GPH hierarchy.
- Configure Part warranty and open a Repair Part for the same Unit/Part after a prior closed Repair.
- Verify warranty state: no history / active / expired / review evidence.
- Verify the One2many Warranty button and Prior Warranty Repair smart navigation.
- Verify Repair Code and Repair Job display Assembly Code independently of Component Category.
- Print Repair Order and confirm Assembly output.
- Run multi-company and unauthorized RPC/import tests.
- Upgrade a second time and confirm no duplicate records/XML IDs and no source loss.




