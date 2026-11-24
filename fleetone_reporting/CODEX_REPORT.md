
# FleetOne Reporting — Runtime Closure 19.0.2.0.3

- Earliest runtime root cause: `fleetone.vehicle.license.expiry_date` rejected by the Reporting SQL ORDER BY safety guard because the delegated child field is non-stored.
- Correction: preserve expiry-period semantics, use stored child SQL order, then deterministic bounded live-date sorting.
- Same-family Compliance/Expiry adapters audited as one family.
- Reporting Source Static: PASS.
- Reporting predecessor/current-composite contract: PASS.
- Reporting negative mutation guard: 49/49 PASS.
- Windows Odoo runtime acceptance for 19.0.2.0.3: NOT YET CLAIMED.

# FleetOne Reporting — Runtime Closure 19.0.2.0.2

- Runtime-proven defect: L2 PM Due attempted SQL ORDER BY on non-stored `fleetone.vehicle.pm.schedule.next_due_date`.
- Root owner correction: deterministic stored order `vehicle_id, service_level, repair_code, id`; live due fields remain read-only evidence after search.
- Whole-family closure: runtime SQL-domain and SQL-order guards applied to all fixed Reporting adapters.
- Latent sibling closed: Tire Attention KPI no longer domains on non-stored `fleetone.tire.condition_state`; it uses bounded live evaluation.
- v19.0.2.0.1 relation-comodel safety and savepoint recovery are preserved.
- Windows Odoo runtime acceptance for 19.0.2.0.2 is NOT YET CLAIMED.

# FleetOne Reporting — 19.0.2.0.1 Runtime Closure

Windows runtime evidence on 2026-09-27 proved that L1 Operational / Transaction failed while normalizing Fuel facts: `fleetone.fuel.ticket.driver_id` is `hr.employee`, but `fleetone.reporting.line.driver_id` is `fleetone.driver`. Numeric Many2one IDs are now never copied across comodels. Reporting resolves typed Vehicle/Driver/Partner/Location identities, bridges HR Employee to the canonical FleetOne Driver through `fleetone.driver.employee_id`, validates normalized relation targets/company before INSERT, and isolates each Reporting Run in a database savepoint so SQL/constraint failure evidence remains writable.

All 33 fixed report adapters and 15 KPI sources remain in scope. No report/KPI definition, predecessor ownership, ACL, record rule, or source business workflow is reduced.

Source authority:
- latest technical composite SHA-256: `6cc39a7f05e814c9cd6a255b9e8dffc0eb6655f38718e30a9f7113cfc8241f92`
- governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`
- Windows runtime log SHA-256: `53b61bd1f8024140b0a492b276ad5b4b0d8c583a3e7885395b3b19cdf7816dc3`
- Windows runtime acceptance for 19.0.2.0.1: NOT YET CLAIMED

# Codex Report — FleetOne Reporting

**Codex executed for this build: NO.**

Codex is not the architect of FleetOne Reporting. Architecture, model ownership, preservation requirements, dependency direction, security boundaries, UI/UX requirements, and acceptance gates are fixed by the Enterprise Development Guardrail before any implementation worker may act.

If Codex is later used after a proven Odoo runtime failure, it may modify only `fleetone_reporting`, must consume the complete failure evidence, and may perform at most **two correction cycles per proven failure class**. It may not delete features/tests/XML IDs to become green, weaken ACL/record-rule/backend checks, convert fixed adapters into arbitrary dynamic execution, introduce dependencies on #37+, add Core247 coupling, or redesign model ownership.

A correction is accepted only when it preserves the original bridge contracts and all current enterprise functionality and when the exact failed runtime class is retested. If two bounded attempts do not resolve the same failure class, stop and return the evidence for architectural review rather than retrying indefinitely.

## Final source/static evidence

- Version: `19.0.2.0.0`.
- Authoritative composite: `fleetone(20260826-042353).md`, SHA256 `fee8a1b525eb2117844a8b658ff170c12becb8d8528b5b75e000d6072bd90757`.
- 8 persistent models, 3 transients, 33 fixed report adapters, 15 fixed KPI sources.
- Search/List/Form coverage: 8/8/8; 55 object buttons; 115 XML IDs.
- 110 prepared Odoo runtime test methods; not executed here.
- Source, predecessor-contract and negative/mutation validators are required to pass deterministically before packaging.
- `SOURCE_READY_FOR_ODOO_RUNTIME_TEST` may be YES after those gates; `MOVE_READY` remains NOT_YET_CLAIMED until real Odoo 19 install/upgrade/runtime acceptance.


