# FleetOne AI Predictive — Direct Full Corrected Build Report

Project: FleetOne standalone  
Addon: `fleetone_ai_predictive` #40  
Target: Odoo 19 Community  
Version: `19.0.2.0.3`  
Authoritative technical baseline: latest supplied composite SHA-256 `b2e0932be40eb38e72ceca2e7853a0f6661997ae0686272b3da5b1b11e9ff19c`  
Windows runtime acceptance: NOT YET CLAIMED for 19.0.2.0.3

## Runtime repair 19.0.2.0.3
- Runtime-proven defect: SQL search on non-stored `fleetone.tire.condition_state`.
- Same-family latent defect closed: SQL search on non-stored `fleetone.trip.is_overdue`.
- Stored/search-adapted feature fields continue through guarded ORM domains.
- Live-only features use bounded recordset filtering after Vehicle-scoped searchable domains.
- Exact immutable Feature Snapshot hash evidence is reused before create.
- No predecessor record is mutated and the existing interpretable scoring model is preserved.

# FleetOne AI Predictive — Direct Full Corrected Build Report

Project: FleetOne standalone
Addon: `fleetone_ai_predictive` #40
Target: Odoo 19 Community
Version: `19.0.2.0.2`
Functional blueprint: FleetWise Documentation Version 6
Authoritative technical baseline: `fleetone(20260828-065627).md`
Codex role: bounded implementation worker only
Runtime: not claimed until Windows Odoo proves install/upgrade.


## Frozen source evidence
- Packaged source files: 73
- Persistent AI-owned models: 9
- Transient wizards: 4
- Tracker AI bridge preserved: 9/9
- Search/List/Form: 9/9
- Predecessor assertions: 33
- Negative guardrail classes: 17
- Odoo tests prepared: 5; executed: NO
- Windows install/upgrade validated: NO
- MOVE_READY: NOT_YET_CLAIMED

## Runtime repair 19.0.2.0.1
- Earliest proven root cause: Odoo 19 rejects `category_id` on `res.groups`.
- Bounded fix: added `res.groups.privilege`, moved category linkage to that privilege, and linked the five existing AI groups by `privilege_id`.
- No AI business model, scoring logic, predecessor contract, ACL XML ID, or role implication was removed.

## Final validation status
- Source/static validation: PASS
- Owned/transient view-field contracts: PASS (231 fields; 15 object buttons; 3 explicit search domains)
- Odoo 19 security privilege hierarchy: PASS
- Predecessor assertions: 33 PASS
- Negative guardrail classes: 17 PASS
- Windows Odoo runtime re-activation: NOT YET VALIDATED

## Runtime repair 19.0.2.0.2
- Earliest proven root cause: `fleetone.ai.explanation` has no `name` field, but `view_ai_explanation_search` referenced `<field name="name"/>`.
- Bounded fix: replaced the invalid Search View field with the real `feature_label` field.
- Full owned/transient view-field audit found no second mismatch.
- Deterministic validator now rejects unknown view fields, invalid object-button methods, unknown Search-domain fields, and unknown group-by fields before runtime.
- No predictive business model, scoring formula, forecast formula, predecessor ownership, security role, ACL, or Tracker bridge contract changed.

## Runtime repair 19.0.2.0.3
- Windows runtime evidence proved `fleetone.tire.condition_state` is live/non-stored and cannot be compiled into SQL.
- Full feature-source audit also identified `fleetone.trip.is_overdue` as the same defect family.
- Both are now bounded live evaluations after Vehicle-scoped searchable domains; all ordinary feature domains pass through a stored/search-adapter guard.
- No predecessor lifecycle data is mutated; AI remains read-only toward #1–#39.

