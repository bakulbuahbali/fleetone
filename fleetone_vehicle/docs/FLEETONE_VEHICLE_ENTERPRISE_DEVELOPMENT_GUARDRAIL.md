



# FleetOne Vehicle — Enterprise Development Guardrail

## Project Identity Preflight — Hard Gate 0

- PROJECT: FleetOne standalone enterprise fleet management on Odoo 19 CE.
- ADDON: `fleetone_vehicle`, development order #5.
- AUTHORITATIVE BASELINE: active original source in the 14 Aug 2026 full FleetOne export, excluding basenames beginning with a digit; FleetWise Documentation Version 6 as functional blueprint.
- PRESERVATION RULE: no active model/field/method/business intent disappears silently; ownership moves require an explicit Master Model Registry decision.
- ALLOWED CHANGE: Odoo 19 compatibility hardening, canonical-model reconciliation, security, enterprise UX, source tests, and explicit downstream contracts.
- FORBIDDEN CHANGE: Core247 dependency/integration, duplicate operational vehicle master, later-addon engine implementation, test weakening, or hidden feature deletion.
- CURRENT VERIFIED STATUS: predecessor addons Base/Security/Vendor/Cost supplied in the full export; Vehicle source/static package generated here; Windows runtime not executed.

## Hard Gate 1 — Codex bukan architect

Architecture, ownership, fields, UI and acceptance criteria are defined in this package. Codex was not used. Any future Codex use is bounded implementation only and may not redesign scope.

## Hard Gate 2 — Existing function preservation

All original active executable vehicle models are inventoried. Vehicle-owned intent is preserved here; later-domain models are moved to named owners with explicit contracts. `fleetone.vehicle.master` is reconciled into canonical `fleet.vehicle`, not silently dropped.

## Hard Gate 3 — Enterprise completeness bukan sekadar test pass

Static/tests do not equal completion. Runtime install, upgrade, transaction smoke and real role/security acceptance remain separate.

## Hard Gate 4 — Full structural inventory

See `FLEETONE_VEHICLE_FULL_STRUCTURAL_INVENTORY.md`, `FLEETONE_VEHICLE_ORIGINAL_CONTRACT_INVENTORY.md`, and the Master Model Registry. The original ledger enumerates each primary model target plus its fields, methods, and legacy constraint names before ownership decisions.

## Hard Gate 5 — Human-friendly coding structure

Business rules are separated into short security, lifecycle, integrity, integration and navigation sections. No dynamic model factory or generated business code is used.

## Hard Gate 6 — Professional form design

The standard Odoo Fleet form is extended, not replaced. Real lifecycle actions, statusbar, smart buttons and notebook pages map to Unit Master use cases.

## Hard Gate 7 — UI/UX matrix per model

See `FLEETONE_VEHICLE_UI_UX_MATRIX.md`.

## Hard Gate 8 — Search view wajib

Vehicle search is extended and each new persistent browsable model has an explicit search view.

## Hard Gate 9 — List view enterprise quality

Condition and Picture list views expose useful operational columns, optional fields and real row actions.

## Hard Gate 10 — Security tidak boleh dikalahkan UI

Manager checks exist in backend methods. Unit ID and lifecycle cannot be bypassed by editing hidden/read-only fields through RPC/import.

## Hard Gate 12 — Code style human friendly

Names are domain-oriented and sections remain manually editable.

## Hard Gate 13 — Comments yang berguna

Comments explain ownership boundaries, security rationale and why a design differs from legacy FleetWise; decorative comments are avoided.

## Hard Gate 14 — Codex retry limit

Future Codex repair is limited to three bounded source repair cycles maximum. No nested Codex and no endless retry loop.

## Hard Gate 15 — Enterprise completeness matrix

See `FLEETONE_VEHICLE_ENTERPRISE_COMPLETENESS_MATRIX.md`. Source/static PASS is not runtime completion.





