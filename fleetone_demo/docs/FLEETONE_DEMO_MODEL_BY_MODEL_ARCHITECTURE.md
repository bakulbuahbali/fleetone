

# FleetOne Demo — Model-by-Model / Bounded-Journey Architecture

Version: `19.0.3.0.26`  
Journey catalog: `2026.09.21.MBM3`

## Authority
Governing source: `modelbymodel.md`. Latest technical source: `fleetone(7).md`.

Source SHA-256: `ae14d7a71e865c32dbdbd225dedacd7c688b8bc75214a587bc7f5b0ec1499faf`  
Governing prompt SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`  
Runtime log SHA-256: `8ea7c313fbc66dd8764b1ddd3710a301e709fa00b1397084ef51dd885cf98803`

## 19.0.3.0.26 Alerts exact-source and progress observability closure
`domain.alerts` is one deterministic aggregate: source Contract `DEMO-CONTRACT-001`, Alert Rule `DEMO-CONTRACT-EXPIRY`, and the exact Alert Event whose rule/source/dedupe identity matches that pair. The producer invokes the Alerts owner's fixed single-source evaluator only. Broad candidate scans and unrelated same-company Contract alerts cannot satisfy owner evidence.

Journey progress is computed from the active MBM3 catalog itself. The Control Center exposes PASS/Total, Remaining, percent complete, current position/name/state, and READY/PARTIAL/BLOCKED/FAILED/WAITING counts through the `Journeys Progress` smart button. This is read-only progress reconstruction; it does not create a second execution engine or modify Journey state.

The runtime stop at Alerts places the Dataset at Journey 37 of 51 with 36 PASS (70.59%) and 15 non-PASS Journeys remaining. Execute Next 10 remains the same shared `execute_key()` orchestration and remains fail-closed.

# FleetOne Demo — Model-by-Model / Bounded-Journey Architecture

Version: `19.0.3.0.25`  
Journey catalog: `2026.09.21.MBM3`

## Authority
Governing source: `modelbymodel(20260924-104611).md`. Latest technical source: `fleetone(20260924-105140).md`.

Source SHA-256: `1340bde2c39962ea0501324c92121e942dfeee2ba17767946e8a6e6efd93db6b`  
Governing prompt SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`

## 19.0.3.0.25 PM / Repair / Recall canonical work-code closure
The Quick support-master identity `QUICK/MASTER/PM-REPAIR-CODE` is owned by `fleetone.pm.repair.code` and is the same canonical maintenance work-code model consumed by PM, Recall, Repair jobs, Ticklers, and Maintenance History. `domain.recall` must resolve that exact registry target; a global fallback or parallel Repair-owned work-code model is forbidden.

`DEMO Recall E001` is resolved uniquely by deterministic subject + Demo Company, then validated against the Hero-E model/manufacturer, canonical `DEMO-PM-CHECK` PM Repair Code, and `repair_order` action. Existing relationship drift is reconcilable only while Recall is Draft/Ready. Active/terminal drift remains fail-closed. Journey owner metrics use the same relationship contract, so mere subject existence cannot make Recall PASS.

Execute Next 10 remains unchanged: repeated shared `execute_key()` execution, maximum ten Journeys, stop on first non-PASS. Existing PASS progress remains intact because the catalog remains MBM3.

# FleetOne Demo — Model-by-Model / Bounded-Journey Architecture

Version: `19.0.3.0.24`  
Journey catalog: `2026.09.21.MBM3`

## Authority
This migration changes **HOW** the existing authoritative FleetOne demo dataset is executed; it does not redefine **WHAT** the dataset must contain. Governing source: `modelbymodel(20260924-091353).md`. Latest technical source: `fleetone(20260924-092133).md`.

Source SHA-256: `dc1df5d2f2dd8f0a3c3d037cf42585820aafddd14380c6c68d87607c1c047672`  
Governing prompt SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`

## 19.0.3.0.24 Repair / Workshop / Maintenance History closure
`domain.repair`, `domain.workshop`, and `domain.maintenance_history` now form one deterministic maintenance aggregate rooted at `DEMO-REPAIR-A001`. The canonical location is `LOC-NLD-WS` / `NLD-WS`, which must be active, belong to the Demo Company, have `location_type=workshop`, and `is_workshop=True`. Repair create passes this location explicitly. Existing deterministic Repair evidence may reconcile location only in Draft through the owner model; later workflow states remain immutable for this migration repair.

Workshop resolves the same Repair Order and one `DEMO-WS` Workshop Site on `NLD-WS`; it no longer selects the newest company Repair. Maintenance History sync is bounded to that Repair only. Journey owner metrics for all three domains are relationship-specific, preventing unrelated company records from satisfying validation. Execute Next 10 remains shared-engine and fail-closed; the MBM3 catalog is unchanged.



# FleetOne Demo — Model-by-Model / Bounded-Journey Architecture

Version: `19.0.3.0.23`  
Journey catalog: `2026.09.21.MBM3`

## Authority

This migration changes **HOW** the existing authoritative FleetOne demo dataset is executed; it does not redefine **WHAT** the dataset must contain. The governing execution architecture is `modelbymodel(20260924-083102).md`. The latest technical source truth is `fleetone(20260924-083643).md`. FleetWise Documentation Version 6 remains the functional benchmark reference.

Source SHA-256: `0f359151018fa14b5da4765ed6adc7c291c4f810cabbd80f9a8427ceaaf9c786`  
Governing prompt SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`  
FleetWise V6 SHA-256: `c6779b431bdea8a105902211bb41b0bd117d6be214708e1f9b3ea13f1fe06024`

## 19.0.3.0.23 One-to-one Quick-group migration closure

The remaining one-to-one Enterprise domains that reuse a historical Quick bounded group now use the same migration discipline as split-domain reuse. Inventory, Purchase, Tire, PM, Tickler, Assignment and Trip first attempt exact complete-group resolution against one canonical active Quick owner in the same Demo Company. Every expected registry slot, fixed model key, target, ownership type, parent provenance, source-Dataset deterministic payload and baseline lifecycle state must validate before the current Enterprise Dataset receives `reference_only` bindings.

This is deliberately aggregate-aware. Tire validates all four Tire inventory records together; Tickler, Assignment and Trip validate their owner-created child evidence; Purchase validates its RFQ plus line relationship. Partial or ambiguous group ownership never falls through to create. If no canonical foreign owner exists, a deterministic business-identity collision guard checks the owner model before mutation and blocks unregistered/non-canonical legacy collisions.

One-to-one group bindings are also used as exact Journey owner evidence. This matters for Tire because valid Quick Tires are intentionally unmounted inventory; they must not be rejected merely because a generic Enterprise owner count searched only hero-vehicle-mounted records.

Execute Next 10 remains unchanged, shared-engine, bounded to ten Journeys and fail-closed at the first non-PASS result. Catalog remains `2026.09.21.MBM3`.

## 19.0.3.0.22 Active legacy-owner reference adoption

When an exact split-domain deterministic record is still actively owned by an earlier Quick Dataset, Enterprise does not steal ownership and does not reconcile that foreign-owned record to the current Dataset's clock. It proves one canonical Quick owner, the same Demo Company, the expected `QUICK/...` registry identity/model key, a non-reset source lifecycle, and exact semantic/workflow agreement with the owning Dataset's own deterministic Quick payload. Only then is the target adopted as `reference_only`.

This preserves valid legacy progress while keeping ownership truthful. Ambiguous owners, non-Quick owners, company mismatch, source-payload drift, or unsafe lifecycle state remains fail-closed.

Reset Preview is cross-Dataset reference-aware: an owned target cannot be deleted while another active Demo Dataset references that exact target. This protects both reused transaction evidence and reusable support-master references from dangling reset side effects.

## 19.0.3.0.21 Legacy semantic reconciliation closure

Split-domain deterministic identity reuse now implements the governing migration classifications rather than treating every semantic difference as fatal. Exact existing evidence is first resolved by deterministic owner identity and Demo Company. An unchanged record is ADOPTED. A drifted record is RECONCILED only if historical Demo Registry evidence proves `created_owned`/`side_effect_owned`, every changed direct field is explicitly allowed for that owner domain, and the owner lifecycle provides a safe writable state. Otherwise the Journey BLOCKS/FAILS closed.

The reconciliation path deliberately separates discovery from mutation. Sudo is restricted to exact candidate/provenance reads; any mutation is performed on a record re-browsed through normal owner authority under the Dataset company scope. Deterministic identity and company are immutable. Fuel/Fluid use reset-to-draft and validate actions around mutable business values; Transfer/Supplies use owner reset-to-draft where applicable. Workflow state is never directly written. Reconciled owner evidence is registered as `reference_only` for the current Enterprise Dataset and the shared engine receives a distinct Reconciled metric.

Execute Next 10 remains orchestration over the same shared engine and stops at the first non-PASS Journey. The Journey catalog remains `2026.09.21.MBM3`, so already validated progress is not reset solely by this implementation correction.

## 19.0.3.0.19 Enterprise bounded Quick-reuse closure

The Journey Engine resolves reusable transaction context through `bootstrap_for_dataset()` for both Quick and Enterprise profiles. Enterprise support-master preparation is exact and fail-closed: current Dataset evidence is resolved first; a prior complete unambiguous 23-record supplement may be adopted as `reference_only`; otherwise a new deterministic supplement is produced for the Dataset. Partial or conflicting reusable evidence blocks execution.

Enterprise Journeys that share a historical Quick aggregate are sliced at the domain boundary: Fuel and Fluid, Transfer and Supplies, and Tool Inventory and Tool Assignment. Each Journey therefore creates/validates only its own deterministic business identities while still using the existing Quick owner-model helpers and the one shared Journey Engine. Execute Next 10 only orchestrates repeated `execute_key()` calls and stops at the first non-PASS state.


## Single execution engine

All generation entry points converge on `fleetone.demo.journey.engine`:

- Reconcile Existing Dataset
- Execute Current
- Execute Next
- Generate Full
- legacy `action_generate()` compatibility entry
- Source Contract validation as Journey 01

`Generate Full` is orchestration over the same ordered registry and `execute_key()` path used by step-by-step execution. There is no active second dataset generator.

## Persistent Journey Registry

`fleetone.demo.journey` stores ordered execution evidence per Dataset. Each row contains sequence, key, owner addon, primary/dependent models, prerequisites, Master Prompt traceability, business-key policy, company scope, generation/validation/reconciliation contract, reset ownership, workflow and idempotency policy, metrics, timestamps and failure evidence.

Runtime states are exactly:

`WAITING → READY → RUNNING → PASS`, with bounded `PARTIAL`, `BLOCKED`, and `FAILED` outcomes.

Legacy classifications are explicit:

`ADOPT / RECONCILE / REBUILD / BLOCK / MISSING`, plus `CREATED` and `Not Checked` runtime evidence.

## Legacy migration

Existing records are not discarded simply because the execution architecture changed. Reconciliation validates actual registry/business targets and reconstructs progress. Exact identities already present and valid are adopted; ambiguous/partial/invalid evidence fails closed instead of creating duplicates.

## Quick profile

Quick is decomposed into 15 ordered journeys. The existing proven Quick data contract is preserved:

- 20 reusable Foundation references
- 54 owned/side-effect Registry slots
- 47 created-owned + 7 side-effect-owned
- 11 deterministic identity buckets / 16 direct sequence-sensitive records
- E4 `2026.09.09.27E4`
- E5 `2026.09.09.30E5`
- mutable production-sequence dependency: 0

The E4 transaction producer is now dispatched by bounded business group while preserving owner workflows and the existing Reset/Rebuild ownership contract.

## Enterprise profiles

Existing source-backed enterprise master generation is decomposed into bounded stages first. All remaining official FleetOne domain requirements #6–#40 stay visible in the registry. A domain without a finished bounded producer is `BLOCKED`, never silently skipped or declared PASS.

The L1–L8 reporting sufficiency requirements are also explicit registry gates. They remain fail-closed until the required meaningful historical/transactional populations and source-derived evidence exist.

## Reset / Rebuild

The established ownership-aware Reset Preview, owner API lifecycle, Safe Reset, Rebuild, company scope, deterministic identity and registry-bound reset adapters are preserved. Journey migration does not weaken predecessor ACLs/rules and does not use broad `name ilike DEMO` deletion.

## Acceptance boundary

Source/static/package PASS means the addon is structurally ready for the user's Windows Odoo runtime test. It does **not** claim native runtime PASS. Runtime completion remains journey-by-journey and stops at the first FAILED/BLOCKED contract with evidence.

## Dataset-bound company scope

For an existing Dataset with `demo_company_id`, reconciliation and per-Journey execution first activate the explicit dual-company scope (`Demo Company` + `control_company_id`). This is the same least-privilege scope used by Validate/Reset/Rebuild. It is mandatory before Foundation/owner targets such as `stock.warehouse` are validated. Scope failures become persistent Journey `BLOCKED` evidence; they are not hidden by sudo and are not converted into duplicate generation.

## Immediate post-PASS dependency propagation

A Journey that validates PASS now immediately triggers validation-only reconstruction of all downstream Journey states in dependency order. Existing valid legacy payload is ADOPTED/PASS, the first missing Journey becomes READY, and later dependent Journeys remain WAITING. This is the same reconciliation logic used by the explicit **Reconcile Existing Dataset** action; no second state engine or duplicate generator exists.

The progression pass is non-mutating for business owner models. Owner mutations only occur when the READY Journey is explicitly executed through the shared `execute_key()` path.
## Execute Next 10 bounded accelerator (19.0.3.0.17)

`Execute Next 10` is not a new generator. It repeatedly invokes the same `execute_key()` shared Journey Engine for at most ten consecutive Journeys. Every iteration performs normal prerequisite checks, owner execution, validation, evidence update, and progress reconstruction. The first Journey that does not validate `PASS` stops the batch. A JSON diagnostic attachment records all attempted Journeys and structured traceback evidence for the stopping failure.




## Component lifecycle deterministic event identity (19.0.3.0.18)

Components continue to execute Draft → In Stock → Installed through `fleetone_component` owner lifecycle APIs.  The bounded Demo context supplies deterministic event display references before owner event `create()` normalization so immutable Receive/Install evidence cannot collide on fallback `New`.  Odoo 19 company context uses `with_company()`; deprecated `force_company` is forbidden.  Execute Next 10 remains a bounded fail-closed orchestrator over shared `execute_key()`.

## 19.0.3.0.20 — Split-domain deterministic adoption

Enterprise Journeys that split a shared Quick aggregate use an exact identity-first contract:

`resolve deterministic identity → validate semantic/company/provenance → adopt reference-only OR create through owner API → validate Journey`.

This applies to Fuel, Fluid, Transfer, Supplies, Tool Inventory, and Tool Assignment. Existing records owned by another Demo Dataset are blocked. Existing pre-v20 Journey progress is preserved; v20 aliases are additive resumability evidence and do not force historical PASS Journeys back to zero.


