# Changelog

## 19.0.3.0.45 — 2026-10-12 — Runtime Cleanliness R1

canonical compute dependency; release validation metadata; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.3.0.44 — Reset Fast Exact Closure
- Simplified Reset closure without reducing authoritative dataset scope.
- Purchase and protected child cascades are now a fast path, not a fragile acceptance dependency.
- Any surviving exact `side_effect_owned` registry target is deleted by exact record identity with ACL and post-delete verification; parent registry projection is provenance evidence, not duplicate destructive authority.
- Removed the Purchase parent-registry drift failure family from deferred reset closure.
- Added Runtime Build Identity, Runtime Python Source, and Runtime Reset Contract directly to the Dataset UI so the loaded Python worker is visible.
- Preserved owner workflow for transaction roots, exact registry ownership, cross-dataset reference protection, deterministic generation, Journey Engine, idempotency and final validation.

## 19.0.3.0.44 — Purchase aggregate relation-truth reset closure

Reset no longer uses `parent_logical_key` as destructive routing authority for Purchase children. The exact active Purchase line registry rows are reconciled against their current literal `purchase.order.line.order_id`; only children belonging to the exact registered Purchase parent enter that bounded aggregate. Deferred finalization is now a safety net that can re-enter the same exact aggregate only when the surviving line resolves to an exact active `created_owned` Purchase parent. Unresolved ownership drift fails closed with a new diagnostic. No broad Purchase search or unregistered child deletion is allowed.


## 19.0.3.0.44 — Purchase bounded-aggregate reset + full-path closure

Windows runtime proved that the installed Odoo/FleetOne Purchase aggregate cannot be accepted on an assumed parent database cascade alone. Reset now treats the exact registered `purchase.order` plus its exact registered `purchase.order.line` rows as one bounded transactional aggregate: cancel the exact parent through `button_cancel()`, prove each registered child still belongs to that parent, unlink only those exact children under normal ACL/rules, unlink the exact parent, then prove both parent and children absent before terminal ownership evidence is accepted. No heuristic lookup, broad delete, sudo bypass, or unregistered child deletion is introduced. Deferred verification remains verification-only. The surrounding Reset Preview → Confirmation → Safe Reset → clean-state verification → Rebuild/Generate Full → Validate Dataset path remains on the existing shared deterministic engine.



## 19.0.3.0.44 — Purchase deferred-cascade database-truth closure

Windows runtime on v40 still stopped at `Purchase line expected cascade deletion but still exists.` after the Purchase owner lifecycle had reached deferred child verification. The deferred verifier now flushes/invalidates the fixed `purchase.order.line` model and checks the exact registered child id directly in the fixed PostgreSQL `purchase_order_line` table. This removes ORM record/cache ambiguity from the destructive acceptance gate while preserving the owner contract: Purchase Order remains `OWNER_ACTION_THEN_RESETTABLE`, Purchase Order Line remains `side_effect_owned / CASCADE_RESETTABLE`, and no direct child-unlink fallback is introduced. The verifier is fail-closed for any model other than the fixed Purchase line owner.

## 19.0.3.0.40 — DB-cascade cache coherence + clean-state closure

Windows runtime on v39 reached destructive execution and proved the Purchase root owner lifecycle ran far enough to enter deferred child verification, but the Purchase Order Line verification still used a prefetched `browse().exists()` view immediately after parent deletion. v40 invalidates the literal child model before every deferred parent-cascade verification, for Purchase Line and the complete protected baseline cascade family. Clean-state verification is also strengthened: every terminal `reset_deleted` / `cascade_deleted` owned row must resolve to an actually absent target before Reset can be declared clean or Rebuild can proceed. No direct child unlink fallback is introduced; parent ownership/cascade semantics remain authoritative.

## 19.0.3.0.39 — Enterprise Reset → Clean-State → Rebuild closure

Full/Sales/Training Reset Preview no longer classifies the exact non-destructive Enterprise master spine as a blocking defect. `RESET_UNSUPPORTED` master rows are preserved only when their fixed literal adapter proves the exact registered target; resettable transactional rows still execute their owner-safe adapters and fail closed on drift. Retained Demo-company owner sequences are accepted as exact rebuild infrastructure, clean-state verification distinguishes preserved master anchors from resettable payload, and Rebuild continues through the same shared Journey Engine. The confirmation action remains visible; backend fresh-preview, typed-confirmation, authority, fingerprint, and blocker checks remain authoritative.

# FleetOne Enterprise Demo Dataset — 19.0.3.0.39

## 19.0.3.0.39 — Foundation Company multi-projection reset closure

Reset Preview/Reset/Rebuild now treat the validated reusable Foundation binding as the canonical Demo Company provenance. Multiple Dataset-local active registry projections that resolve to that same exact `res.company` target are valid when every projection is `reference_only`; cardinality alone is no longer treated as ownership ambiguity. Any destructive ownership projection still fails closed. No Dataset reset or regeneration is required.


# FleetOne Enterprise Demo Dataset — 19.0.3.0.36

Final Journey UI synchronization closure. Execute Next 10 now chains an Odoo client form reload after its diagnostic notification so non-stored Journey Progress counters and controller/validation badges are refreshed from committed database reality in the same operator action. The shared Journey Engine, MBM3 51-Journey catalog, fail-closed Final Validation, Hero A-F exact namespace contract, Dataset identity, and all existing PASS evidence remain unchanged. No Dataset reset or regeneration is required.


# FleetOne Enterprise Demo Dataset — 19.0.3.0.35

Final Hero A-F namespace closure. Final Enterprise Dataset Validation now uses Odoo exact-pattern operator `=like` for the `HERO-%` namespace when detecting unexpected Hero registry rows. Reusable Foundation evidence such as `FOUNDATION/FND-HERO-A` is therefore no longer misclassified as an extra enterprise Hero, while exact `HERO-A` through `HERO-F` target validation remains fail-closed. No Dataset reset or regeneration is required.


# FleetOne Enterprise Demo Dataset — 19.0.3.0.34

Final Enterprise Dataset Validation current-reality closure. Windows runtime v33 reached the final Journey after one PASS Journey and returned BLOCKED without a Python traceback. v34 preserves catalog `2026.09.21.MBM3`, all 51 Journeys, Reporting 19.0.2.0.3, AI Predictive 19.0.2.0.3, and the same Dataset. Final acceptance now reconstructs the 50 predecessor Journey states from current database reality before validation; validates Hero A–F by six exact logical keys and live `fleet.vehicle` targets; validates reserved Demo email domains on exact Company/Partner/Employee owner fields rather than presentation labels; and returns/surfaces the exact blocking check detail through Execute Next 10. Fail-closed final acceptance and L1–L8 reporting requirements remain unchanged.

Authoritative source SHA-256: `dbbba351eefbc690c4b4abbbf097e9dad7ea635980f436085d61780cb06d7605`  
Governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`  
Runtime log SHA-256: `bade7508652443cb4f8791ea612da3d153e497d0450d60950a1d235a741f7456`  
FleetWise V6 SHA-256: `c6779b431bdea8a105902211bb41b0bd117d6be214708e1f9b3ea13f1fe06024`  
Windows Odoo runtime acceptance for v34: NOT YET CLAIMED.

# 19.0.3.0.33

Runtime L7 evidence-density closure. Windows runtime v32 reached L7 without an owner Reporting exception, but the gate correctly remained fail-closed at `current_lines=1<5`. v33 preserves Reporting 19.0.2.0.3 and broadens L7 acceptance only through real owner-derived compliance/governance reports: Compliance, Vehicle License, Driver Credential, Documents, Insurance Policy, Contract, Violation, Alerts, Unit Overview and Driver Overview. L7 now requires at least 7 Done runs, 10 current lines, 3 source models, 3 categories, at least one exception and at least one non-exception. No threshold is weakened and no filler Reporting line is created.

Authoritative source SHA-256: `0a685dca7c5b2ac38879bb29e0ce5306dddc551592e1415de2e3fc0627953099`  
Governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`  
Runtime log SHA-256: `2824d36933e91b3334b918665d14cdb024b98832482c2af96d74057f07ff8fa1`  
Windows Odoo runtime acceptance for v33: NOT YET CLAIMED.


# 19.0.3.0.32
- Raised Source Compatibility minimum to `fleetone_reporting >= 19.0.2.0.3`.
- Source Compatibility now requires Reporting `_sort_live_date_records` together with existing SQL-domain/order safety methods.
- Preserved MBM3 catalog, all 51 Journeys, shared execution engine, Journeys Progress, Dataset identity, and existing PASS progress.
- No L7 threshold or reporting requirement was reduced.

# Changelog

## 19.0.3.0.31
- Closed L5 Analytical / Decision-Support sufficiency against the runtime-proven 3-line/2-model/2-category narrow evidence set.
- L5 now reuses fixed owner Reporting runs across Unit, Driver, Inventory, Tire, Cost, Fuel, Repair, Maintenance and Trip evidence.
- Thresholds are strengthened to 7 Done runs, 16 current lines, 5 source models and 5 categories; no token/filler data and no scope reduction.
- Catalog remains 2026.09.21.MBM3 and legacy PASS progress is preserved.

# Changelog

## 19.0.3.0.30
- Raised the Reporting runtime closure gate to `fleetone_reporting >= 19.0.2.0.2`.
- Source Compatibility now also requires Reporting SQL domain/order safety methods and KPI bounded live-evaluation methods.
- Preserved MBM3, 51 Journey catalog, Journeys Progress, shared Execute Next 10 engine, and all valid Dataset progress.
- No Dataset scope, identity, sequence, reset, or L1-L8 requirement was reduced.

## 19.0.3.0.29 — Reporting owner relation-integrity runtime closure

Version `19.0.3.0.29` preserves Journey Catalog `2026.09.21.MBM3`, the shared Journey Engine, Execute Next 10 fail-closed semantics, Journeys Progress, and all valid Dataset progress.

The 2026-09-27 runtime stopped at `reporting.l1_operational` because owner `fleetone_reporting 19.0.2.0.0` copied an `hr.employee` Fuel-driver numeric ID into a normalized `fleetone.driver` foreign key. The owner addon is corrected as `fleetone_reporting 19.0.2.0.1`; Demo Source Compatibility now requires that minimum version before reporting journeys execute. Demo does not duplicate Reporting business logic or bypass the owner.

No Dataset reset or new Dataset is required. Upgrade the corrected Reporting owner first, then this Demo addon, and continue the same `FODEMO/2026/00003` with Execute Next 10.

Source authority:
- latest technical composite SHA-256: `6cc39a7f05e814c9cd6a255b9e8dffc0eb6655f38718e30a9f7113cfc8241f92`
- governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`
- Windows runtime log SHA-256: `53b61bd1f8024140b0a492b276ad5b4b0d8c583a3e7885395b3b19cdf7816dc3`
- Windows runtime acceptance for v29: NOT YET CLAIMED

## 19.0.3.0.28 — Final validation resumability + L1–L8 sufficiency closure

Version `19.0.3.0.28` preserves Journey Catalog `2026.09.21.MBM3`, the shared Journey Engine, Execute Next 10 fail-closed semantics, and Journeys Progress.

The runtime-proven Final Validation deadlock is closed: historical failed validation evidence is retained for audit but cannot pre-block a fresh Final Enterprise Dataset Validation attempt. Final validation now revalidates all 50 predecessor Journeys and all eight gate-specific L1–L8 reporting sufficiency contracts.

Reporting sufficiency is no longer satisfied by one generic Reporting Run. Each level has deterministic owner-generated report evidence over the Dataset reference-date 24-month window, immutable normalized lines, minimum meaningful multi-report density, and level-specific exception/dimensional/stakeholder checks. L6 additionally requires the deterministic `DEMO-FLEET` workspace with three fixed tiles and a completed snapshot refresh.

No Dataset reset or new Dataset is required. Existing genuinely valid PASS progress is preserved; any prior reporting PASS that existed only because of the old generic-run heuristic is intentionally revalidated.



# Changelog

## 19.0.3.0.27
- AI Predictive owner-contract closure: Demo Source Compatibility now requires `fleetone_ai_predictive >= 19.0.2.0.3`.
- Preflights the AI service live-feature safety API before Journey execution.
- Preserves Journeys Progress, shared Execute Next 10, existing PASS rows and MBM3 catalog.


## 19.0.3.0.26 — Alerts Exact-Source Contract + Journeys Progress
- Closed the runtime-proven `domain.alerts` failure after eight PASS Journeys. The previous producer could return any same-company Contract alert before evaluating the deterministic Demo Contract, so unrelated Alert evidence could short-circuit generation while exact owner evidence remained missing.
- Alerts now resolves only `DEMO-CONTRACT-001`, exact rule `DEMO-CONTRACT-EXPIRY`, and the exact `fleetone.alert.event` bound to that rule/source pair.
- Alert generation uses the owner rule `_evaluate_single_source("fleetone.contract", contract.id, notify=False)` adapter; broad `action_run_now()` scanning is forbidden for Demo generation.
- Alert owner validation checks company, rule, source model/id, dedupe key, owner-derived severity/due date, and open/acknowledged workflow state.
- Source Compatibility now preflights `fleetone.alert.rule`, `fleetone.alert.event`, the `rule_id` relation, required fields/selections, and the fixed single-source owner methods.
- Added `Journeys Progress` smart button and live summary: PASS/Total, Remaining, percentage, current position, READY/PARTIAL/BLOCKED/FAILED/WAITING counts.
- Enterprise catalog remains `2026.09.21.MBM3`; Execute Next 10 remains shared-engine and fail-closed.

# Changelog

## 19.0.3.0.25
- Closed runtime-proven Recall Campaign registry model drift: `QUICK/MASTER/PM-REPAIR-CODE` now resolves only as `fleetone.pm.repair.code`.
- Removed all Demo producer references/fallbacks to non-canonical `fleetone.repair.code`.
- Added deterministic `DEMO Recall E001` candidate resolution with ambiguity fail-closed.
- Recall owner evidence now validates Demo Company, manufacturer, model, canonical `DEMO-PM-CHECK` PM Repair Code, and `repair_order` action type.
- Existing Recall identity drift may reconcile only in owner-safe `draft` / `ready`; later workflow states remain blocked.
- Subject-only Recall owner-count bypass removed.
- Added five Recall-family mutation guards to both Model-by-Model and main negative suites.
- Journey Catalog remains `2026.09.21.MBM3`; Execute Next 10 remains shared-engine and fail-closed.

## 19.0.3.0.24 — Repair / Workshop / Maintenance-History Owner-Scope Closure
- Closed the Windows runtime failure where `domain.repair` attempted to create an Inside Repair without an explicit Repair Location and the owner model rejected it with `Inside Repair requires a Repair Location.`
- Added canonical Enterprise Workshop Location resolution for `LOC-NLD-WS` / `NLD-WS`; it must be active, company-correct, `location_type=workshop`, and `is_workshop=True`.
- Repair `DEMO-REPAIR-A001` is now created with explicit `location_id=NLD-WS`; existing deterministic Draft evidence may reconcile only that owner-safe location drift, while non-Draft drift remains fail-closed.
- Workshop no longer chooses the latest Repair Order in the company. It consumes the exact `DEMO-REPAIR-A001`, validates/creates one `DEMO-WS` site on `NLD-WS`, and rejects ambiguous or drifted site/order evidence.
- Maintenance History synchronization is bounded to the same deterministic Repair aggregate instead of all Repair Orders in the Demo Company.
- Repair, Workshop and Maintenance History owner metrics are aggregate-specific and cannot PASS from broad hero/company heuristics.
- Execute Next 10 and Journey Catalog `2026.09.21.MBM3` remain unchanged.
- Windows Odoo runtime for 19.0.3.0.24 is NOT RUN / NOT CLAIMED until user execution.


## 19.0.3.0.23 — One-to-One Quick-Group Legacy Adoption / Tire Family Closure
- Closed the runtime-proven Tire failure where Enterprise `_run_quick_group("tire")` still called Quick owner `create()` and collided with existing deterministic Tire ID `NLDQTIRE000001`.
- Added complete foreign Quick-group adoption for Inventory, Purchase, Tire, PM, Tickler, Assignment and Trip. Reuse requires one canonical active Quick owner in the same Demo Company plus the exact expected registry slots, model keys, ownership types, parent provenance, source-Dataset deterministic payload and baseline workflow semantics.
- Valid foreign group targets are registered to the current Enterprise Dataset as `reference_only`; foreign ownership is never mutated or transferred.
- Added exact pre-create business-identity collision guards so unregistered, partial, non-canonical or ambiguously owned legacy targets fail closed before owner SQL mutation.
- Added exact current-Dataset Quick-group owner evidence so Tire Journey validation recognizes the four intended unmounted inventory Tires rather than relying on the generic hero-vehicle owner heuristic.
- Applied the closure family-wide to prevent the same failure from moving from Tire to PM, Tickler, Assignment or Trip.
- Execute Next 10 and Journey Catalog `2026.09.21.MBM3` remain unchanged.
- Windows Odoo runtime for 19.0.3.0.23 is NOT RUN / NOT CLAIMED until user execution.


## 19.0.3.0.22 — Active Legacy-Owner Reference Adoption / Reset Safety Closure
- Closed runtime failure where `NLD-Q-SUP-01` was correctly detected as actively owned by another Demo Dataset, but migration stopped before classifying that owner as an earlier canonical Quick Dataset.
- Added exact foreign-owner validation: one active owner only, Quick profile only, same Demo Company, canonical `QUICK/...` registry slot/model key, non-reset lifecycle, and exact validation against the source Dataset's own deterministic Quick payload/workflow state.
- Current Enterprise Dataset adopts validated foreign-owned evidence as `reference_only`; it never mutates or steals the source Dataset's reset ownership.
- Added cross-Dataset Reset Preview protection so an owned target cannot be deleted while another active Demo Dataset references the exact model/record.
- Execute Next 10 remains unchanged and fail-closed over the shared `execute_key()` engine.
- Journey catalog remains `2026.09.21.MBM3`; prior PASS progress remains resumable.
- Windows Odoo runtime for 19.0.3.0.22 is NOT RUN / NOT CLAIMED until user execution.

## 19.0.3.0.21 — Provenance-Gated Legacy Semantic Reconciliation Closure
- Closed the Windows runtime Supplies failure where deterministic `NLD-Q-SUP-01` was correctly resolved but carried a legacy `transaction_date` (`2026-08-31`) instead of the current Dataset-relative value (`2026-09-20`).
- Added the missing governing migration outcome between strict ADOPT and FAIL: exact deterministic legacy evidence may be **RECONCILED** only when historical Demo ownership is proven and the drift is explicitly owner-safe.
- Reconciliation is family-wide for the split Quick aggregates. Fuel, Fluid, Transfer and Supplies each have an explicit writable-field allowlist; Tool Inventory and Tool Assignment remain strict adopt/create because no owner-safe semantic rewrite is required.
- Reconciliation never mutates through `sudo()`, never rewrites deterministic identity/company, and never writes workflow state directly. Fuel/Fluid use public `action_reset_to_draft()` / `action_validate()` lifecycle actions; Transfer/Supplies only use owner reset actions where supported.
- Existing foreign-Dataset active ownership, ambiguous identity, unknown field drift, missing Demo provenance, or unsafe workflow state remains fail-closed.
- Journey execution now propagates a separate `reconciled` metric from the bounded Enterprise producer while valid existing evidence remains registered as `reference_only` for the current Dataset.
- Execute Next 10 remains bounded orchestration over the same shared `execute_key()` path and still stops at the first non-PASS Journey.
- Catalog remains `2026.09.21.MBM3`; valid prior Journey progress is preserved. Windows Odoo runtime for 19.0.3.0.21 is NOT RUN / NOT CLAIMED until user execution.

## 19.0.3.0.20 — Enterprise Split-Domain Legacy Adoption / Idempotency Closure
- Closed the Windows runtime Supplies failure where deterministic `NLD-Q-SUP-01` already existed in the Demo Company but the Enterprise Supplies slice still attempted owner `create()`, causing `fleetone_supplies_tx_document_company_unique`.
- Shared Quick aggregate slices now resolve the exact deterministic owner identity before creation, validate company/semantic/relational payload fields, reject ambiguous identities, and block records actively owned by another Demo Dataset.
- Valid legacy/Quick records are adopted as `reference_only` Enterprise aliases; owner mutation remains non-sudo and creation occurs only after exact absence is proven.
- Applied the same resolve/adopt-before-create contract to Fuel, Fluid, Transfer, Supplies, Tool Inventory, and Tool Assignment so the defect family cannot simply move to a sibling split-domain Journey.
- Enterprise alias progress is resumable and reset-safe: pre-v20 PASS progress continues to use existing owner metrics, while v20-created/adopted aliases become exact evidence for subsequent retries.
- Execute Next 10 remains bounded fail-closed orchestration over the same shared `execute_key()` Journey Engine and still stops at the first non-PASS Journey.
- Catalog remains `2026.09.21.MBM3`; no Dataset scope, predecessor ACL/rule, owner workflow, or prior valid progress is reduced.
- Windows Odoo runtime for 19.0.3.0.20 remains NOT RUN / NOT CLAIMED until the upgraded package is executed on the user's instance.

## 19.0.3.0.19 — Enterprise Quick-Reuse Foundation + Split-Domain Closure
- Runtime-proven Supplies failure closed: Enterprise `_quick_context()` no longer calls Quick-only `bootstrap_for_quick()`; it now enters the controlled Dataset-aware `bootstrap_for_dataset()` path.
- Added Enterprise support-master closure for the exact Quick supplement contract: resolve current Dataset evidence, adopt only a complete unambiguous 23-record prior set as `reference_only`, or create deterministically when no reusable set exists; partial/ambiguous sets fail closed.
- Split shared Quick transaction aggregates for Fuel/Fluid, Transfer/Supplies, and Tool Inventory/Tool Assignment so separate Enterprise Journeys create only their own bounded owner records and do not replay already-PASS sibling domains.
- Preserved owner APIs/workflows, Demo Registry provenance, MBM3 catalog/progress, Dataset dual-company scope, and ownership-aware reset semantics.
- Execute Next 10 remains unchanged as bounded fail-closed orchestration over the shared `execute_key()` Journey Engine and stops on the first non-PASS Journey.
- Added positive/static and negative mutation guardrails for Dataset-aware bootstrap, Enterprise support-master resolution, split-domain dispatch, and Supplies deterministic identity.
- Windows Odoo runtime for 19.0.3.0.19 remains NOT RUN / NOT CLAIMED until the upgraded package is executed on the user's instance.

# Changelog

## 19.0.3.0.18 — Component Event Identity + Odoo 19 Company Context Closure
- Closed the runtime-proven Components & Warranty failure where Receive and Install lifecycle events both fell back to `name=New`, violating owner `UNIQUE(company_id, name)`.
- Added a Demo-only `fleetone.component.event` extension that supplies deterministic `DEMO-CME-<serial>-<event_type>` display identity only when the bounded Component producer explicitly enables its internal context. The owner lifecycle APIs and owner `create()` chain remain authoritative.
- Removed deprecated Odoo 19 `force_company` usage from custom Enterprise owner execution and owner-sequence preflight; `with_company(Demo Company)` is authoritative while `allowed_company_ids` continues to preserve Demo + control companies.
- Preserved **Execute Next 10** unchanged as fail-closed orchestration over shared `execute_key()` with downloadable diagnostic evidence.
- Added positive/negative MBM guards for deterministic Component event identity and for rejection of any `force_company` regression.
- Catalog remains `2026.09.21.MBM3`; existing PASS progress is reconciled rather than reset.


# Changelog

## 19.0.3.0.17 — Dual-Company Registry Scope + Execute Next 10
- Closed the runtime-proven `fleetone.demo.record` create denial during Components & Warranty owner-sequence registration. Demo Company remains the active `env.company`, but custom owner producer/preflight contexts now retain both Demo Company and Dataset control company in `allowed_company_ids`, matching the existing controller/registry record-rule architecture.
- Kept the security boundary intact: no ACL widening, no record-rule weakening, and no sudo mutation of Journey/business records or diagnostic evidence.
- Added **Execute Next 10** as bounded orchestration over the existing shared `execute_key()` path. It executes at most ten consecutive Journeys and stops immediately at the first non-PASS state.
- Added downloadable JSON batch diagnostics with Journey metrics, structured failure evidence, and traceback. The latest attachment is linked from the Dataset Control Center while prior attachments remain audit evidence.
- Added positive/negative static guards for dual-company owner scope, shared-engine batch execution, fail-closed batch semantics, and diagnostic evidence.
- Preserved Catalog `2026.09.21.MBM3` so validated existing Journey progress is reconciled rather than reset by a catalog-version change.


# Changelog

## 19.0.3.0.16 — Owner Sequence Company-Context Contract Closure
- Closed the Windows runtime recurrence where Component Receive/Install owner events still resolved `fleetone.component.event` to fallback `New` even after Demo-company sequence reconciliation.
- Bound the entire custom Enterprise owner call graph to the authoritative Demo company using both `with_company(company)` and explicit `allowed_company_ids` / `force_company`, so nested owner-created records resolve sequence codes in the same company scope as their business records.
- Applied the same company-context contract to every custom sequence-backed Enterprise producer, not only Components, preventing the defect family from moving to License, Repair, Workshop, Payroll, Alerts, Reporting, Integration, Mobile, or AI owner paths.
- Preserved deterministic business identity: production/display sequence values remain owner display references only and are never used as Demo idempotency keys.
- Added positive and negative Model-by-Model guardrails for company-context propagation before owner mutation.

## 19.0.3.0.15 — Demo Registry Selection Contract Closure
- Closed the Windows runtime failure where owner-sequence compatibility infrastructure was registered with invented `delete_strategy=RETAINED_INFRASTRUCTURE`, while `fleetone.demo.record.delete_strategy` accepts only its declared Selection vocabulary.
- Created Demo-owned compatibility sequences now use the canonical protected pair `ownership_type=retained_immutable` + `delete_strategy=IMMUTABLE_RETAINED`; existing owner sequences remain `reference_only` + `REFERENCE_ONLY`.
- Added a whole-model static registry-enum audit: every literal `ownership_type` and `delete_strategy` passed by production model code must resolve to the actual Selection values declared by `fleetone.demo.record`.
- Added a negative mutation reproducing the exact invalid `RETAINED_INFRASTRUCTURE` value so this ORM-conversion defect cannot pass packaging again.
- Preserved the owner-sequence preflight, Component Draft → In Stock → Installed lifecycle, existing journey progress, and ownership-aware reset semantics.

## 19.0.3.0.14 — Owner Sequence Contract Closure
- Runtime-proven closure for `fleetone.component.event` UNIQUE(company_id, name) failures when an older database lacks the owner event sequence and both Receive + Install fall back to `New`.
- Added bounded Demo-company owner-sequence reconciliation for `fleetone.component.registry` and `fleetone.component.event` without modifying global/other-company owner configuration.
- Added fail-closed ambiguity detection for duplicate active company-specific owner sequences.
- Added stable Demo Registry evidence for created compatibility sequences (retained infrastructure) or existing owner sequences (reference only).
- Hardened MBM3 positive/negative guardrails so Component lifecycle sequence closure cannot regress silently.

## 19.0.3.0.13 — Component PM owner-constraint closure
- Closed the Windows runtime failure in `domain.component` where the deterministic `fleetone.component.template` selected `pm_interval_type=km` without a positive `pm_interval_km`.
- The bounded Component producer now supplies the actual owner contract: 20,000 km PM interval, zero unused hour/day intervals, and a 1,000 km advance reminder.
- Preserved Draft → In Stock → Installed lifecycle execution through Component owner actions.
- Added a Model-by-Model static hard gate and negative mutation class so a PM-enabled kilometer template with zero/missing km interval is rejected before packaging.
- No dataset scope, journey identity, prior PASS progress, or owner lifecycle semantics were reduced.

## 19.0.3.0.12 — Runtime owner-producer closure
- Corrected the runtime-proven `domain.component` failure by implementing deterministic Component Registry evidence through Draft → In Stock → Installed owner lifecycle actions.
- Replaced the remaining non-Quick no-op Enterprise domain path with explicit bounded owner producers for credentials, licenses, documents, meter, repair, workshop, recall, payroll, violation, contract, insurance, compliance, alerts, reporting, dashboard, integration, mobile and AI evidence.
- Added exact custom-producer dispatch and owner-API static gates plus negative mutations so a future `implemented=True`/no-op regression fails packaging.
- Preserved fail-closed semantics: no domain is marked PASS merely because its handler was called.

# 19.0.3.0.12 — MBM3 Enterprise Bounded Producer Closure

- Replaced the MBM2 `DOMAIN_PENDING` / `REPORTING_PENDING` placeholder catalog with MBM3 implemented bounded Enterprise producer wiring.
- Added `fleetone.demo.enterprise.journey.producer` with explicit Quick-producer reuse for Inventory, Fuel/Fluid, Transfer/Supplies, Purchase, Tire, PM, Tickler, Tools, Assignment and Trip, plus bounded owner API execution for Tracker, Maintenance History, Alerts, Reporting, Dashboard and AI Predictive.
- Corrected owner model contracts to `fleetone.payroll.time.line` and `fleetone.driver.violation`.
- Added controlled shared Foundation bootstrap for Enterprise datasets through `bootstrap_for_dataset()` while preserving one reusable Foundation and one execution engine.
- Added protected `retained_immutable` registry handling so immutable evidence is not forced through destructive reset adapters.
- Rewrote Model-by-Model validator for Catalog `2026.09.21.MBM3`; pending producers are forbidden by static acceptance.
- Source/static validation PASS, MBM3 negative mutation PASS (38/38), N7 deterministic reconciliation PASS, N7 negative PASS (5/5), Python compileall PASS, XML 14/14 PASS, CSV 1/1 PASS.
- Native Windows Odoo runtime remains NOT RUN / NOT CLAIMED.

# 19.0.3.0.10 — Enterprise Reset-Probe / Controller-Recovery Contract Closure

- Closed the full `reset_unsupported` enterprise-master identity-probe family. Reconciliation can prove existence of Demo Company, Partner, Location, Vehicle Brand/Model, Employee, Driver, Driver Status History and Vehicle records without treating them as resettable.
- `reset_unsupported` remains fail-closed for unlink access, Reset Preview mutation, and reset execution; enterprise masters are never silently deleted.
- Fixed `Vehicle Brand & Models` post-generation validation failure: `Unsupported standard Demo reset model: fleet.vehicle.model`.
- Hardened stale Dataset controller recovery: historical Journey failure can return `Failed -> Generated` only when no active Journey is BLOCKED/FAILED and no blocking final-validation evidence exists. Stale validation scalar state with zero blockers returns to `Not Validated`, never false PASS.
- Preserved 51 Full Enterprise Journeys, shared Journey Engine, legacy progress, deterministic identity, ownership registry, and runtime-proven Quick 15/15 scope.

# 19.0.3.0.9 — Model-by-Model Dataset Controller State Synchronization Closure

Runtime evidence: Full Enterprise `Execute Next` validated **Operational Locations** PASS and opened **Vehicle Brand & Models [READY]**, while the Dataset form statusbar still displayed **Failed**. The Journey graph had recovered, but the legacy Dataset controller lifecycle had not.

Root contract: Journey execution called `run_atomic_payload(..., final_state=dataset.state)`. After any earlier Journey exception had set `dataset.state = failed`, a later successful retry cleared `failure_step` / `failure_message` but wrote the same stale `failed` state back as its success final state. This created an impossible UI combination: bounded Journey PASS/READY progression with controller FAILED.

Closure:
- every successful non-final bounded Journey now ends the controller operation in `generated`;
- final Dataset validation remains the only owner allowed to move the Dataset to `ready`;
- explicit Reconcile repairs the historical v0.8 residue only when Dataset is `failed`, there is no current validation failure, there is no active BLOCKED/FAILED Journey, failure-step evidence is already clear, and proven Demo payload exists;
- real validation failures and active Journey failures remain fail-closed and are never masked;
- Journey catalog remains `2026.09.21.MBM2`; existing 51-Journey progress is preserved.

No dataset reset, no ownership change, no predecessor mutation, no ACL/rule broadening, no scope reduction, and no alternate execution engine are introduced. Native Windows runtime for 19.0.3.0.9 remains NOT_RUN until user upgrade/resume.


# 19.0.3.0.8 — Enterprise Reserved `_register` Runtime Closure

Runtime evidence: after 19.0.3.0.7, Full Enterprise `Execute Current` reached bounded Journey `enterprise.company` and failed with `TypeError: 'bool' object is not callable`.

Full-path source audit found the exact same Odoo ORM collision family already proven historically in Quick E4: `_register` is Odoo model-registration metadata (boolean), so it is not a safe callable helper name. `fleetone.demo.enterprise.profile` had reintroduced `def _register(...)` and multiple `self._register(...)` calls. The first Full Enterprise registry handoff exposed the collision.

19.0.3.0.8 renames the Enterprise helper to `_register_demo_record()` and rewrites every Enterprise call site. A whole-addon static gate now rejects both `def _register(` and `self._register(` anywhere under `fleetone_demo/models`, preventing the same defect family from moving to another journey. The proven v0.7 Foundation email reconciliation contract remains unchanged.

The shared Journey Engine also logs full Python traceback with `_logger.exception(...)` before persisting bounded Failure Evidence, so any next runtime failure remains fail-closed in the UI but is directly traceable in `odoo.log`.

No dataset reset, catalog reset, sudo/SQL bypass, predecessor mutation, ownership change, or business-volume change is introduced. Native Windows Odoo runtime remains NOT_RUN until executed on the target database.

# FleetOne Demo 19.0.3.0.7 — Retained Foundation Company Semantic Reconciliation Closure

- Native Windows Odoo runtime on 2026-09-21 proved 19.0.3.0.6 correctly stopped duplicate Company creation and adopted the reusable Foundation, but the retained `PT Nusantara Logistics Demo` Company still carried the historical `office@nusantara-logistics.example.invalid` value created before 19.0.3.0.5.
- The defect family was the migration boundary between corrected source literals and already-persisted reusable Foundation data; changing the source payload alone cannot mutate retained Foundation records.
- Full Enterprise Company execution now performs one provenance-gated bounded RECONCILE only for the canonical `FND-COMPANY` anchor and only for the exact runtime-proven historical email value. Unknown email drift remains fail-closed.
- The outbound safety firewall is not relaxed: the resulting Company must be exactly `office@example.invalid`, and no arbitrary subdomain is accepted.
- Journey execution now propagates `reconciled_count` separately from `created_count` and `adopted_count`, so Control Center evidence shows RECONCILE rather than incorrectly reporting the migrated Company as a pure ADOPT.
- No name-only Company adoption, no broad `sudo`, no predecessor ACL/rule change, no reset-ownership change, and no Dataset reset are introduced.
- Catalog `2026.09.21.MBM2`, existing 51-journey Full Enterprise progress, Quick 15/15 runtime-proven baseline, and official FleetOne #1-#40 scope are preserved.
- Native Windows Odoo runtime for 19.0.3.0.7 remains NOT_RUN until user upgrade/resume.

# FleetOne Demo 19.0.3.0.6 — Enterprise Foundation Adoption / Duplicate-Identity Closure

- Native Windows Odoo runtime on 2026-09-21 proved `enterprise.company` attempted to create `PT Nusantara Logistics Demo` even though the reusable Quick Foundation already owns that canonical Demo Company; PostgreSQL correctly rejected the duplicate through `res_company_name_uniq`.
- Full-path audit found the collision family extends beyond Company: Customer East, Yard, Customer East site, DemoMotors/Hauler 300, Driver A aggregate, and Hero A are also canonical reusable Foundation identities shared with Full Enterprise.
- Enterprise stages now ADOPT those exact validated Foundation records as `reference_only` registry evidence and create only the missing Enterprise records. No name-only adoption is allowed.
- If the canonical Company name exists without validated Foundation provenance, Enterprise generation fails closed with an explicit provenance diagnostic instead of relying on a database unique-constraint exception.
- Enterprise stage Created metrics now report only newly created records; adopted Foundation records remain visible as Adopted through the same Journey metrics.
- Existing 51-journey Full Enterprise progress, Quick 15/15 runtime-proven baseline, shared execution engine, company scoping, Reset/Rebuild ownership semantics, and Catalog `2026.09.21.MBM2` are preserved.
- Native Windows Odoo runtime for 19.0.3.0.6 remains NOT_RUN until user upgrade/resume.


# FleetOne Demo 19.0.3.0.5 — Reserved Demo Email Contract Closure

- Native Windows Odoo runtime on 2026-09-21 proved Full Enterprise `enterprise.company` reached the real Demo safety firewall and failed because the Company producer used `office@nusantara-logistics.example.invalid`, while `fleetone.demo.safety.assert_safe_email()` requires the exact reserved host suffix `@example.invalid`.
- Audited the complete Demo email payload family instead of relaxing the safety firewall. The Enterprise Company and reusable Quick Foundation Company now use `office@example.invalid`; all Enterprise partners, people, Quick customer/driver/vendor identities already use the exact `@example.invalid` host.
- Added bounded runtime safety assertions before Enterprise partner/person creation and reusable Foundation/Quick master identity creation so future generator drift fails at the producing journey.
- Added source/static scanning of all explicit email literals in Demo model code plus two negative Model-by-Model mutations proving both Enterprise and Foundation Company regressions are rejected.
- Quick 15/15 runtime-proven payload semantics, Journey Catalog `2026.09.21.MBM2`, Full Enterprise 51-journey progress, shared execution engine, company scoping, ownership-aware Reset/Rebuild and official FleetOne #1-#40 dependency scope are unchanged.
- Existing Full Enterprise Dataset progress is preserved; after upgrade, resume the same Dataset at `enterprise.company`.
- Native Windows Odoo runtime for this repair remains NOT_RUN until user upgrade and resume.

# FleetOne Demo 19.0.3.0.4 — Model-by-Model Journey Journal Runtime Closure

- Runtime evidence on 2026-09-21 proved Full Enterprise `Execute Current` reached `enterprise.company` but failed before its producer because `fleetone.demo.generation.log.operation_type` received the dynamic value `journey:enterprise.company`.
- Generation Journal now has one canonical `journey` operation type; the exact Journey identity is retained in `step` as `JOURNEY/<journey_key>` and in `dataset.current_operation_type` as `journey:<journey_key>`.
- Atomic runtime rejects unsupported non-Journey operation types and records Journey-specific failure steps.
- Shared execution engine, 51-journey Full Enterprise catalog, Quick 15/15 runtime-proven baseline, legacy reconciliation, reset/rebuild ownership, and MBM2 catalog identity are preserved.
- Added static + negative regression gates for Journey journal Selection compatibility and normalization.
- Native Windows runtime for this repair remains NOT_RUN until user upgrade and resume.

# FleetOne Demo 19.0.3.0.3 — Immediate Model-by-Model Progress Propagation

- Native Windows runtime on 2026-09-21 proved Source Contract and Reusable Quick Foundation reached PASS, while Journey 30+ still showed stale WAITING even though their current Existing counts were already visible.
- Root contract closure: after any Journey validates PASS, the shared engine immediately re-evaluates every downstream Journey in dependency order using the same reconciliation metrics. Valid legacy payloads are ADOPTED/PASS, the first missing Journey becomes READY, and later dependants remain WAITING.
- `Reconcile Existing Dataset` and post-execution state propagation now share `_refresh_progress_chain()`; there is no second state engine.
- The current execution's `created_count` is persisted before validation, so CREATED versus ADOPTED metrics are correct in the same request.
- Dataset company-scope closure from 19.0.3.0.2 remains unchanged; no sudo, ACL broadening, duplicate generation, or Master Prompt scope reduction is introduced.
- Quick remains 15 journeys, 20 Foundation references, 54 owned/side-effect records, 31 transactional journey records, deterministic identities, and the existing Reset/Rebuild owner contracts.
- Journey catalog advances to `2026.09.21.MBM2`.
- Native Windows Odoo runtime for 19.0.3.0.3 remains NOT_RUN until user upgrade/reconciliation.

# FleetOne Demo 19.0.3.0.2 — Model-by-Model Dataset Company Scope Closure
- User runtime on 19.0.3.0.1 proved Reconcile Existing Dataset reached Journey 02 but blocked while validating retained Foundation `stock.warehouse` under the incidental web-client company context. Odoo logged `Access Denied ... model: stock.warehouse` while the action itself returned 1/15 PASS.
- Audited the complete Journey execution family rather than patching only the Foundation read. Reconcile and Execute This Journey now activate the same explicit Demo + control company scope already proven by Validate/Reset/Rebuild before any Dataset-bound owner/Foudation target is read.
- The scope is least-privilege: it reuses `fleetone.demo.company.scope.activate_for_dataset()`, requires existing Allowed Companies membership, does not enroll companies during reconciliation, does not use `sudo()`, and does not weaken predecessor record rules.
- Company-scope authorization/ambiguity now projects to persistent Journey BLOCK evidence instead of leaking an RPC traceback. The first affected Journey records model/business-key/operation/company/dependency/exception evidence and downstream Journeys remain WAITING.
- Reconciliation notifications now include the first non-PASS Journey diagnostic, so Control Center monitoring identifies the exact blocker without requiring server-log inspection.
- Resolved Journey rows clear stale failure evidence when current database reality validates again.
- Quick Journey catalog remains 15 bounded journeys; exact 20 Foundation references, 54 owned/side-effect records, 31 transactional journey records, deterministic identities, E4/E5 producers, Reset/Rebuild ownership semantics and all predecessor addons remain unchanged.
- Native Windows Odoo runtime for 19.0.3.0.2 remains NOT_RUN until user upgrade/reconciliation.


# FleetOne Demo 19.0.3.0.2 — Odoo 19 Menu Action Reference Runtime Closure

- Native Odoo 19 upgrade proved that `ir.ui.menu.action` rejects a bare integer action id.
- Navigation reconciliation now writes the resolved `ir.actions.*` record directly to the Reference field.
- Canonical root reconciliation now preserves `action_demo_datasets`, matching `demo_menu.xml` and the prepared runtime contract test.
- Added static and negative guards against reintroducing `action.id` into `ir.ui.menu.action`.
- Model-by-Model / Bounded-Journey dataset architecture and all dataset cardinality/identity contracts remain unchanged.

## 19.0.3.0.0 — Model-by-Model / Bounded-Journey migration

- Migrated FleetOne Demo execution to a persistent Model-by-Model / Bounded-Journey Registry governed by `2026.09.19.MBM1`.
- Added one shared execution engine for Reconcile, Execute Current, Execute Next and Generate Full; legacy `action_generate()` now delegates to that engine.
- Added explicit WAITING/READY/RUNNING/PASS/PARTIAL/BLOCKED/FAILED states and ADOPT/RECONCILE/REBUILD/BLOCK/MISSING legacy classification.
- Preserved Quick exact contract: 20 Foundation references; 54 owned/side-effect evidence rows = 47 created + 7 side effects; 11 deterministic buckets / 16 direct records; E4 27E4 and E5 30E5.
- Refactored Quick E4 into bounded business-group dispatch without changing owner workflow semantics.
- Split the existing enterprise master spine into bounded source/company/partner/location/vehicle-model/people/hero-unit stages.
- Registered the remaining official FleetOne domain scope and L1–L8 reporting requirements fail-closed instead of silently dropping unsupported scope.
- Added Journey Control Center UI, multi-company rule, ACLs, error evidence, deterministic static validator and negative Model-by-Model guardrail.
- Preserved N7 canonical menu placement under Administration & Integration and existing ownership-aware Reset/Rebuild infrastructure.
- Native Windows Odoo runtime acceptance: NOT_RUN.

# 19.0.1.0.40 — Phase N7 Deterministic Reconciliation

- Reconciled `fleetone_demo` into the canonical `Administration & Integration` domain owned by `fleetone_base`.
- Preserved the stable `fleetone_demo.menu_fleetone_demo` XMLID; no second permanent Demo application root is introduced.
- Added an idempotent deterministic navigation reconciler based only on stable XMLIDs.
- Retired the v38 recovery root and child XMLIDs when they exist in an upgraded database.
- Added explicit child authorization and root discoverability without granting business CRUD authority through menu visibility.
- Added N7 static validator, runtime contract tests, and evidence.
- Preserved all generator, reset/rebuild, compatibility, deterministic identity, predecessor ownership, and mutable-sequence closures.
- Windows Odoo runtime remains NOT_RUN.

# 19.0.1.0.34 — Source Compatibility runtime-purity / Ready ownership closure

- Full-path audit of v33 identified the remaining runtime contract drift: `run_preflight()` still wrote Dataset `state`, including a same-value write when the Dataset was already `ready`. Dataset `write()` correctly rejects any non-Validate ownership of `ready`, so Source Compatibility could fail with `Ready state is owned by Validate Dataset.`
- v34 makes Source Compatibility strictly source/registry evidence only: it records compatibility status, timestamp, and message, but never writes Dataset lifecycle `state`, `readiness_status`, or readiness evidence.
- Validate Dataset remains the sole owner of `Ready` and readiness evidence. Reset/Rebuild retain their existing explicit lifecycle ownership.
- Added runtime contract tests for preserving both `failed` and `ready` Dataset states across Source Compatibility.
- Added a negative guardrail mutation proving a lifecycle-state write inside Source Compatibility is rejected.
- Preserved all v33 deterministic Quick identities, E4/E5 payloads, ownership/reset adapters, Purchase owner-cancel lifecycle, Workshop Foundation reference, and mutable production-sequence dependency = 0.
- Native Windows Odoo runtime is still NOT_RUN until the user installs/updates v34 and executes the defined acceptance gates.


# 19.0.1.0.33 — Full-path deterministic consolidation build

- Rebuilt `fleetone_demo` directly from the latest supplied FleetOne composite snapshot (`fleetone(20260912-021525).md`), rather than applying a single-error patch.
- Preserved the v32 proven runtime-contract closures as one coherent baseline: explicit Quick deterministic identities, reusable Workshop Foundation reference, Purchase owner-cancel lifecycle, exact ownership/reset adapters, dual-company RPC scope, and Reset Preview planned-action vocabulary closure.
- No mutable production `ir.sequence` is used as the semantic identity source for the Quick sequence-sensitive business buckets; those identities remain explicit and contract-validated before owner creation.
- No predecessor FleetOne addon, ACL/rule, workflow, private token, production sequence, or owner lifecycle was weakened or rewritten.
- v33 is a packaging/consolidation build: it does not claim native Windows Odoo runtime PASS. Native runtime acceptance remains `NOT_RUN` until the user executes the defined gates.
- Added v33 package/source evidence after local static/package checks.

# Changelog

## 19.0.1.0.32 — Reset Preview planned-action vocabulary closure

- Earliest exact native Odoo failure: `ValueError: Wrong value for fleetone.demo.reset.preview.line.planned_action: 'owner_cancel_then_unlink'` during fresh Rebuild Preview materialization.
- Full-path audit classified this as Preview producer↔Selection contract drift introduced when v31 correctly added the Purchase owner-cancel lifecycle; it is not a new Purchase workflow defect and not a sequence defect.
- Registered `owner_cancel_then_unlink` as a human-readable Preview action and added a runtime fail-closed planned-action guard before transient row creation.
- Added deterministic AST cross-contract validation across Preview builder, standard-owner reset producer, and Quick E4 reset producer; every emitted literal action must belong to the Selection vocabulary.
- Added prepared Odoo test coverage and three bounded negative mutations for Selection loss, runtime-guard loss, and producer/Selection drift.
- Reconciled latest composite: all 2,721 non-`fleetone_demo` predecessor files are byte-equivalent to the prior composite under the same extraction normalization; predecessor drift = 0.
- Preserved Purchase `button_cancel() -> verify cancel -> exact unlink`, Quick shape 54 = 47 + 7 with 20 references, E4 `2026.09.09.27E4`, E5 `2026.09.09.30E5`, 11 deterministic identity buckets / 16 direct records, and mutable production-sequence dependency = 0.
- Technical truth: `fleetone(20260910-012200).md` SHA-256 `ca4b8f59c270519983e23fb3df25b5461c358cadc98742fb4b8db8f0620bf7c1`.
- Native Odoo v32 runtime: NOT_RUN.

## 19.0.1.0.31 — Full owner-action Reset/Rebuild lifecycle closure

- Earliest exact native Odoo failure: `In order to delete a purchase order, you must cancel it first.`
- Full-path audit classified this as the missing `OWNER_ACTION_THEN_RESETTABLE` lifecycle for the exact Quick standard Purchase root, not a sequence defect and not a reason to weaken Odoo Purchase.
- Purchase fixed adapter is now `standard_purchase_cancel_then_unlink`: Draft/Cancelled only; Preview models owner-cancel; execution calls public `button_cancel()`, verifies `state == cancel`, then exact-unlinks the registered root.
- Current-actor runtime readiness checks both `write` and `unlink` authority on the exact Purchase Order. Source Compatibility remains non-mutating and now preflights the public owner-action method family for Purchase/Fuel/Fluid/PM.
- Purchase Order Line remains exact `side_effect_owned / CASCADE_RESETTABLE` and is verified absent after parent cascade.
- Preserved E4/E5 business generation code, 54 owned/side-effect rows (47 + 7), 20 Foundation references, 11 deterministic identity buckets / 16 direct records, and mutable production-sequence dependency = 0.
- No predecessor ACL/rule/workflow mutation, no `sudo().unlink()`, no private predecessor capability token import, and no production sequence reset/rewind/synchronization.
- Technical truth: `fleetone(20260910-001507).md` SHA-256 `4b5968dced2b28e3a18f45f082ff29ed876f8a6a5861721f69f05d6c48e8d71c`.
- Master Prompt SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`; FleetWise V6 SHA-256 `c6779b431bdea8a105902211bb41b0bd117d6be214708e1f9b3ea13f1fe06024`.
- Static/source validation: PASS. Negative mutation suite: 168/168 PASS. Native Odoo v31 runtime: NOT_RUN.

## 19.0.1.0.30 — Quick Workshop Foundation / reset-root source-capability closure

- Runtime evidence: v29 Source Compatibility PASS; Generate Quick payload present; Validate Quick = 16 PASS / 1 FAIL at `QUICK-RESET-SEMANTIC-PREFLIGHT`.
- Full Quick reset-root audit proved `fleetone.location` is structurally non-deletable by current FleetOne Base ACL (`perm_unlink=0` for Location Manager); no predecessor ACL/rule is changed.
- Moved `NLD-QWS` from dataset-owned `DIRECT_RESETTABLE` root to reusable Foundation anchor `FND-LOC-WORKSHOP`.
- Added v29→v30 migration that adopts the exact existing Workshop target and reclassifies its Demo Registry row to `reference_only / REFERENCE_ONLY` without business-record deletion.
- Canonical Quick Registry truth: 54 owned/side-effect = 47 created + 7 side effects; Foundation references = 20; total active Registry remains 74.
- Added invariant Source Compatibility reset-root ACL capability preflight for every Quick created root. Current-actor exact unlink checks remain in Validate/Reset runtime gates.
- E4 remains `2026.09.09.27E4`; E5 advances to `2026.09.09.30E5`; deterministic 11-bucket / 16-record identity closure and mutable production-sequence dependency = 0 remain preserved.
- Native Odoo 19 runtime for v30: NOT_RUN.
- Latest authoritative technical truth: `fleetone(20260909-095934).md` (SHA-256 `9b9b1cfd43a2ff0b9382d300f76c4efd1f435b6768d611a5bbd1b07e45e7d90d`), byte-identical to the prior v30 build input.
- Master Prompt SHA-256 remains `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`; FleetWise V6 SHA-256 remains `c6779b431bdea8a105902211bb41b0bd117d6be214708e1f9b3ea13f1fe06024`.
- Final negative guardrail closure: 164/164 mutation classes PASS.

## 19.0.1.0.29 — Source Compatibility Purity / Runtime Authority Split
- User reports that v28 still fails at Source Compatibility. The notification body was not present in the received message, so no exact v28 traceback is claimed by this build.
- Re-audited the complete Quick acceptance path as one contract. v28's multi-company rebind fixed the context of current-record probes, but Source Compatibility still performed the wrong class of probes: current Dataset `unlink` readiness and current operator owner-role possession.
- Source Compatibility is now source/registry-only through `source_contract_issues()`. It validates installed modules, models, fields, selections, methods, XML IDs/security artifacts, internal runtime-service contracts, the complete Quick 15-bucket contract, protected-child source/ACL contracts, and deterministic identity contracts.
- Source Compatibility no longer calls `activate_for_dataset()`, no longer reads current Dataset-owned business records for resetability, no longer calls `check_access("unlink")`, and no longer emits `owner_role:` based on the current operator. `run_preflight()` and `assert_compatible()` use the same pure contract.
- Runtime security remains explicit and fail-closed outside Source Compatibility: E4 `_check_roles()` gates generation before owner creation; `runtime_reset_authority_issues()` combines current owner-role and exact unlink checks; Dataset Validation executes it after Dataset company scoping; Reset Preview/Reset/Verify/Rebuild retain their existing scoped fixed-adapter enforcement.
- No predecessor ACL/rule/workflow/model ownership changes; no `sudo()` owner bypass; no acceptance-time company enrollment; no role escalation; no private owner token import.
- Frozen business semantics unchanged: E4/E5 `2026.09.09.27E4` / `2026.09.09.27E5`; 15/15 Quick prerequisite buckets; 11 sequence-sensitive buckets / 16 direct records; mutable production-sequence dependency = 0; ownership 55 = 48 created + 7 side effects; references 19.
- Static/source validator: PASS after correction. Negative mutation suite expands from 154 to **155** classes, adding Source Compatibility purity and runtime-authority split regressions.
- Authoritative technical truth: `fleetone(20260909-063213).md` (SHA-256 `63e6b4cf6a493775da7ddc0e6eb823b9617ddd2cafea580701b18d9f9f8cfba6`).
- Master Prompt: `FleetOne_MasterPrompt_DemoDataset_V2_REVISED(20260909-061034).md` (SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`).
- FleetWise V6 blueprint: SHA-256 `c6779b431bdea8a105902211bb41b0bd117d6be214708e1f9b3ea13f1fe06024`.
- Odoo 19 v29 runtime remains **NOT_RUN**.

## 19.0.1.0.28 — Source Compatibility Dataset Multi-Company Scope Closure
- User runtime on v27 proved Source Compatibility itself was still executing Quick destructive-readiness `unlink` probes in the incidental web-client company context. The visible Trip, Assignment, and Tool Assignment failures are one shared multi-company scope defect family, not three independent owner ACL defects.
- Audited the complete acceptance path before another native attempt. Validate Quick, Reset Preview, Reset, Verify Reset, Rebuild, and confirmation RPC handoffs already establish the explicit Dataset Demo + control company context. Source Compatibility was the outlier.
- Source Compatibility now conditionally rebinds to `fleetone.demo.company.scope.activate_for_dataset()` once a Dataset has a Demo Company, before any Dataset-bound current-record/ownership/resetability probes. Fresh preflight remains valid before the Demo Company exists.
- The scope is least-privilege Odoo context only: both Demo and control companies must already be in the acting user's Allowed Companies. No `sudo()` owner-record bypass, no company enrollment during acceptance, no owner record-rule change, and no role escalation were introduced.
- Added a fail-closed guard so a Dataset-bound Quick runtime probe cannot silently execute outside the explicit company scope. A genuine membership/authorization defect is now reported as one `company_scope:` compatibility issue rather than a cascade of per-model `unlink_access:` errors.
- Frozen Quick business semantics are byte-identical to v27: 15/15 prerequisite buckets, 11 sequence-sensitive buckets / 16 direct records, E4/E5 contracts `2026.09.09.27E4` / `2026.09.09.27E5`, 55 active owned slots (48 created + 7 side effects), 19 reference bindings, and all deterministic identities are unchanged. Mutable production-sequence dependency remains zero.
- Static/source validator: PASS. Negative mutation coverage expands from 150 to **154** classes, including four Source Compatibility company-scope regressions, all rejected in bounded slices.
- Authoritative technical truth: `fleetone(20260909-052813).md` (SHA-256 `f5e3af05fc6028dab734e09ac23e2c70676350f13b1840124bbd1731c7507108`).
- Master Prompt: `FleetOne_MasterPrompt_DemoDataset_V2_REVISED(20260909-052327).md` (SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`).
- FleetWise V6 blueprint: SHA-256 `c6779b431bdea8a105902211bb41b0bd117d6be214708e1f9b3ea13f1fe06024`.
- Odoo 19 v28 runtime remains **NOT_RUN**; the user's v27 failure is runtime evidence for the defect family, not runtime PASS for v28.

## 19.0.1.0.27 — Full-Path Deterministic Identity / Mutable-Sequence Closure
- Re-audited the complete Quick runtime path as one composite contract instead of treating the previous eight explicit identities as a complete list. The v17 claim was incomplete: it covered direct model-local sequence fallbacks but missed inherited Inventory-document identity generation on Transfer/Supplies and the Odoo Purchase Order `name` sequence fallback.
- Quick now has one explicit deterministic identity contract covering **11 sequence-sensitive E4 buckets / 16 direct records**: Fuel, Fluid, Transfer, Supplies, Purchase Order, Tire, Tickler, Tool Inventory, Tool Assignment, Assignment, and Trip.
- Packaging closure corrected an earlier documentation arithmetic slip: those 11 bucket cardinalities total **16**, not 17, sequence-sensitive direct records. No business payload cardinality or ownership slot changed.
- Added deterministic identities `NLD-Q-TRF-01`, `NLD-Q-SUP-01`, and `NLD-Q-RFQ-01`; preserved the prior eight identity families. E4 verifies exact values/cardinality and rejects blank/`New`/`/` markers before owner creation.
- Source Compatibility now verifies the deterministic identity service, all 11 identity fields, exact Transfer/Supplies inherited sequence hooks, and the existing complete 15-bucket field/method/security/relationship closure before business payload generation.
- Production sequence configuration remains predecessor/owner-owned. `fleetone_demo` does not fabricate, reset, synchronize, or advance production business counters. Reusable Stock warehouse infrastructure remains an owner-created retained Foundation class and is not consumed as a Quick business identity.
- Phase25E4/E5 contract versions advance to `2026.09.09.27E4` / `2026.09.09.27E5` because the generated semantic business names changed. Reset adapters, 55-slot ownership truth (48 created + 7 side effects), 19 references, protected-child deletion semantics, and predecessor addons remain unchanged.
- Static/source validator: PASS. Negative mutation coverage expands from 141 to **150** classes and all 150 are rejected in bounded slices.
- Authoritative technical truth: `fleetone(20260909-041940).md` (SHA-256 `6498d9d0a9a42fd7df753422d2df21f6e7ee9dee3a0b045048ffa128f148abd8`).
- Master Prompt: `FleetOne_MasterPrompt_DemoDataset_V2_REVISED(20260909-041934).md` (SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`).
- FleetWise V6 blueprint: SHA-256 `c6779b431bdea8a105902211bb41b0bd117d6be214708e1f9b3ea13f1fe06024`.
- Odoo 19 v27 runtime remains **NOT_RUN**; static closure is not reported as runtime PASS.

## 19.0.1.0.26 — Complete Quick Protected-Child Delete/Access Closure
- User runtime on 19.0.1.0.25 reached the destructive confirmation and then failed with Odoo Access Error deleting `fleetone.tickler.event`. The immediately preceding owner fix `fleetone_tickler` 19.0.2.0.3 is now part of the source truth and has been upgraded successfully by the user.
- Audited the complete Quick protected-child family before another native attempt: Purchase Order/Line, Tickler/Event, Tool Inventory/Event, Tool Assignment/Event, Assignment/History, and Trip/Event. Tickler is the only source-visible outlier whose parent explicitly invokes child ORM `unlink()`; the other protected children are removed by database cascade from their governed parent.
- Source Compatibility now verifies all 6 child relation contracts (`Many2one` parent identity + `ondelete=cascade`), the narrow Tickler Event Manager read+unlink ACL bridge, and exact current-user unlink access for every active Quick destructive root plus the Tickler child event.
- Reset Preview and Reset execution consume the same fixed-adapter unlink-access closure. Preview therefore fails before confirmation when an ACL/rule cannot authorize a planned deletion; execution repeats the check immediately before mutation to close TOCTOU drift.
- No `sudo().unlink()`, private predecessor token import, arbitrary model dispatch, ACL broadening, or owner lifecycle bypass was added to `fleetone_demo`.
- The runtime-proven Quick generator remains frozen. Phase25E4/Phase25E5 generation files are byte-identical to 19.0.1.0.25; the 15-bucket contract, exact 55-slot ownership truth (48 created + 7 side effects), 19 references, and all 8 explicit deterministic sequence-independent identities are preserved.
- Static validator adds 6/6 protected-child relation closure plus parent/child unlink-access gates. Negative mutation coverage expands from 136 to **141** classes; all 141 were executed in bounded slices and rejected as expected.
- Authoritative technical truth: `fleetone(20260908-045620).md` (SHA-256 `559cc57200c261d9402b4644406c4879fe01d14c24a5e3f8ef96dec649fe94cd`).
- Master Prompt: `FleetOne_MasterPrompt_DemoDataset_V2_REVISED(20260908-045612).md` (SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`).
- Odoo 19 Reset Preview/Reset/Rebuild for 19.0.1.0.26 remains **NOT_RUN** until user execution.

## 19.0.1.0.25 — Reset/Rebuild Multi-Company & RPC Context Closure
- User runtime on 19.0.1.0.24 proved install/upgrade and the previously proven Quick Source Compatibility/Generate/Validate path, then exposed the first destructive-path failure: Reset Preview → Continue raised Odoo `Warehouse multi-company` while reading retained Foundation warehouse **NLD Main Parts & Operations Warehouse** (`stock.warehouse`, Demo Company).
- Audited the entire destructive acceptance family instead of patching the visible warehouse row. Root cause was a shared ordering defect: Reset Preview, Reset execution, and Rebuild performed Demo/Foundation ownership proof before activating the Dataset Demo-company scope; that ownership proof traverses `FND-STOCK-WAREHOUSE`.
- Closed the cross-RPC half of the same defect family: a scoped server recordset is not enough after a modal action returns to the web client, so every Reset Preview/confirmation/refresh/return action now carries deterministic `allowed_company_ids`.
- Acceptance scope is explicitly dual-company and least-privilege: Demo Company first for Stock/owner semantics plus Dataset control company for FleetOne Demo controller/registry record rules. Both must already belong to the user's normal Allowed Companies. No `sudo()` company bypass and no role escalation were introduced.
- Reset Preview now materializes the real preview server-side before opening the modal; Reset/Rebuild confirmation is likewise materialized server-side with the exact preview ID. This removes the former dependency on a later wizard `default_get()` RPC and explains why the v24 first preview could appear to continue and then fail.
- Reset Preview, Reset, Rebuild and confirmation fallback now establish Dataset scope before Foundation/warehouse ownership validation. The existing 55-slot ownership truth, fixed reset adapters, 48/7 distribution, clean-reset handoff and +1 Rebuild binding revision remain unchanged.
- The runtime-proven Quick generator is frozen: Phase25E4, Phase25E5, Quick Master and profile generator are byte-identical to v24; all 8 sequence-independent deterministic business identities remain intact. No predecessor FleetOne addon changed.
- Static validator adds complete destructive company/RPC gates; negative suite expanded from 129 to **136** mutation classes.
- Authoritative technical truth: `fleetone(20260908-020238).md` (SHA-256 `2aa34942a6053ee7b0352da04a0ea860e82ccefd3e5af95e001b6842a7930eb3`), byte-identical to the immediately prior 20260908-013839 snapshot.
- Master Prompt: `FleetOne_MasterPrompt_DemoDataset_V2_REVISED(20260908-020231).md` (SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`).
- Odoo Reset Preview/Reset/Rebuild runtime for 19.0.1.0.25 remains **NOT_RUN** until user execution.

## 19.0.1.0.24 — Odoo 19 Dedicated Menu Field Contract
- User runtime on Odoo 19.0.20251214 proved v23 upgrade fails while loading `views/demo_menu.xml`: `ir.ui.menu` has no field `groups_id`.
- Corrected the dedicated root menu to use Odoo 19 `group_ids`; `parent_id=False`, direct `action_demo_datasets`, application classification, and direct System Administrator/Demo Viewer discoverability are preserved.
- Corrected the prepared runtime test from `menu.groups_id` to `menu.group_ids`; this ensures the same defect is test-detectable instead of duplicated in the test itself.
- Hardened static validation to reject `groups_id` on every direct `ir.ui.menu` record, require `group_ids` on the Demo root, and validate the prepared runtime test uses `menu.group_ids`. Final negative suite: 129/129 PASS.
- Audited the complete latest composite: `fleetone_demo/views/demo_menu.xml` was the only `ir.ui.menu` XML record in the supplied FleetOne source using `groups_id`; FleetOne predecessor menus use standard `<menuitem groups=...>` syntax.
- No Quick generator, deterministic identity, ownership, Validate, Reset, Rebuild, predecessor addon, or Demo Safety backend behavior is changed.
- Authoritative technical truth: `fleetone(20260908-010622).md` (SHA-256 `5ce40b8e9dfef77a3a12a693aca1d30db81d5b5c24928773f18c076801313f27`).
- Master Prompt: `FleetOne_MasterPrompt_DemoDataset_V2_REVISED(20260908-010612).md` (SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`).
- Odoo runtime after v24: NOT_RUN until user upgrade.

# Changelog

## 19.0.1.0.31 — Quick Purchase owner-lifecycle reset closure
- Runtime-proven Rebuild reset defect: Odoo refuses Purchase Order unlink until the RFQ is Cancelled.
- Corrected the fixed Quick Purchase root adapter from draft-direct-unlink to owner `action_cancel()` then exact registered-record `unlink()`.
- Preview now verifies Draft/Cancelled state, write/unlink authority, and owner `action_cancel()` availability without mutating the record.
- Source Compatibility now preflights `purchase.order.action_cancel`.
- Purchase Order Line remains side-effect-owned / cascade-resettable and is verified only after parent deletion.
- No predecessor addon, Quick generation payload, deterministic identity, production sequence, company scope, or ownership cardinality was changed.
- Added negative guardrails preventing owner-cancel loss and compatibility-method preflight loss.

## 19.0.1.0.23 — Dedicated FleetOne Demo Control Plane
- User runtime on v22 proved that the nested `FleetOne -> Configuration -> Demo Dataset` path remained undiscoverable even after source-level ancestor group reachability was corrected.
- Removed the Demo Control Center from the FleetOne menu ancestry entirely. `menu_fleetone_demo` is now an explicit top-level `ir.ui.menu` named **FleetOne Demo**, with `parent_id=False` written explicitly so an upgrade clears any historical parent stored in `ir.ui.menu`.
- The top-level root opens `action_demo_datasets` directly and keeps dedicated children for Demo Datasets, Ownership Registry, Validation Evidence, Generation Journal, and Reusable Foundations.
- Manifest `application=True` makes the NON-PRODUCTION control plane an explicit Odoo application entry; this does not make `fleetone_demo` official FleetOne addon #41.
- Root visibility is granted directly to System Administrator and Demo Dataset Viewer. Backend Generate/Reset/Rebuild authorization, safety latches, source-owner roles, company scope, ownership registry, and destructive confirmation remain unchanged.
- Added static and negative gates for root parent clearing, root action binding, dedicated application classification, and System Administrator/Demo Viewer discoverability.
- Quick Generate/Validate payload and all 8 deterministic sequence-independent business identities remain frozen and unchanged.
- Authoritative technical truth: `fleetone(20260908-003339).md` (SHA-256 `570b39f33a57edd5ac4d47d7eca11e801d2ca3091a42ce6407f920b0d63df471`).
- Master Prompt: `FleetOne_MasterPrompt_DemoDataset_V2_REVISED(20260908-003047).md` (SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`).
- Odoo runtime after v23 remains NOT_RUN until user upgrade.

## 19.0.1.0.22 — Demo Menu Ancestor Reachability Closure
- Latest v21 source still attached `Demo Dataset` under `fleetone_base.menu_fleetone_configuration`, whose FleetOne root/configuration ancestors are restricted to FleetOne Viewer/User roles.
- The Demo root itself allowed System Administrator/Demo Viewer, but `group_demo_viewer` had regressed to implying only `base.group_user`; therefore a valid Demo role could still fail the ancestor-menu visibility chain.
- Restored the original UI discoverability contract: Demo Dataset Viewer implies only `fleetone_base.group_fleetone_viewer` for parent-menu reachability; Demo Manager/Auditor continue to imply Demo Viewer. This does not grant FleetOne functional User/Manager authority.
- Added static and negative gates for the complete child+ancestor menu visibility chain.
- Quick business generator, deterministic identities, Validate, Reset and Rebuild services are unchanged.


# Changelog

## 19.0.1.0.31 — Quick Purchase owner-lifecycle reset closure
- Runtime-proven Rebuild reset defect: Odoo refuses Purchase Order unlink until the RFQ is Cancelled.
- Corrected the fixed Quick Purchase root adapter from draft-direct-unlink to owner `action_cancel()` then exact registered-record `unlink()`.
- Preview now verifies Draft/Cancelled state, write/unlink authority, and owner `action_cancel()` availability without mutating the record.
- Source Compatibility now preflights `purchase.order.action_cancel`.
- Purchase Order Line remains side-effect-owned / cascade-resettable and is verified only after parent deletion.
- No predecessor addon, Quick generation payload, deterministic identity, production sequence, company scope, or ownership cardinality was changed.
- Added negative guardrails preventing owner-cancel loss and compatibility-method preflight loss.

## 19.0.1.0.21 — Post-Reset → Rebuild Full-Path Closure
- User runtime on 19.0.1.0.20 proved **Validate Quick PASS** with Dataset `Ready`, Readiness `Ready`, and `FAIL=0`; Source Compatibility and Generate Quick were already runtime-proven PASS. The successful Quick generator remains frozen.
- Full-path audit of the *remaining* Quick acceptance sequence found a latent local contradiction before asking the user to click Reset: v20 Reset correctly leaves 55 owned slots as terminal audit evidence, but v20 Rebuild Preview/capture still required 55 **active** owned slots. Therefore the published `Reset Quick → Rebuild Quick` sequence could not consume its own clean Reset result.
- Added an exact clean-reset terminal contract: the same 55 logical slots and 48/7 ownership distribution must remain; created roots must be `reset_deleted`, side effects must be `cascade_deleted`, all old exact targets must be absent, references must remain active, Foundation binding must remain valid, and retained/blocked rows must be zero.
- Rebuild now accepts exactly two explicit start modes: `active_payload` or `clean_reset`. The latter is the required handoff after the standalone Reset acceptance gate.
- Rebuild Preview uses the correct start-shape contract and fingerprints registry state **and binding revision**, preventing stale destructive confirmations across reset/rebind transitions.
- A Rebuild started from `clean_reset` verifies the already-completed clean reset instead of executing a second destructive pass or incrementing `reset_revision` again; it then deterministically regenerates the same logical-key set and requires every owned slot to rebind at exactly previous `binding_revision + 1`, followed by exact Ready/PASS validation.
- Active-payload Rebuild remains supported and still performs its own Reset inside the outer rollback savepoint. Phase7 `DOMAIN_PAYLOAD` atomicity is unchanged.
- Audited the full Quick reset adapter/order family against current owner unlink/state constraints; no second source-visible Reset-family defect was found.
- Preserved all 8 explicit sequence-independent Quick business identities and the frozen E4/E5 Generate payload. No predecessor FleetOne addon was changed.
- Authoritative technical truth: `fleetone(20260907-235353).md` (SHA-256 `77c2d6eb9d86e5666df74aa561620356ac41aa76f365c2f2c29dfd5dce84428f`).
- Master Prompt: `FleetOne_MasterPrompt_DemoDataset_V2_REVISED(20260907-235344).md` (SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`).
- Odoo Reset Preview / Reset / Rebuild runtime for 19.0.1.0.21 remains **NOT_RUN** until user execution.


## 19.0.1.0.20 — Quick Validation Ownership Truth & Human Evidence
- Corrected the Quick acceptance contract to match the source-owned Purchase tree: `purchase.order.line` is `side_effect_owned / CASCADE_RESETTABLE`, not `created_owned`.
- Consolidated exact Quick count + ownership type + delete strategy into one 55-slot contract: **48 created / 7 side effects**.
- Added mandatory parent/provenance checks for every Quick side-effect row and exact delete-strategy drift detection.
- Added clean-slate and cross-Dataset active-payload guards so direct Generate cannot collide with deterministic company-unique Quick identities.
- Validate now opens immutable current-run Validation Evidence using the exact returned validation token; FAIL runs default-filter to blocking FAIL lines.
- Dataset Failure Step, Failure Message, and Readiness Summary now project all blocking validation evidence.
- Preserved frozen E4/E5 Generate Quick payload and 8/8 explicit deterministic identities; no mutable production sequence dependence was reintroduced.
- No predecessor FleetOne addon was changed. Odoo Validate/Reset/Rebuild runtime remains NOT_RUN until user execution.
- Final authoritative technical truth for this build: `fleetone(20260907-083857).md` (SHA-256 `1c6bcaf36f86d7882c62ce050cf4cf8cc44d284143a45aff21f995389f9caf24`), byte-identical to the immediately prior `fleetone(20260907-075228).md`.
- Master Prompt: `FleetOne_MasterPrompt_DemoDataset_V2_REVISED(20260907-083850).md` (SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`).


## 19.0.1.0.19 — Quick Acceptance Runtime Closure
- Frozen the already runtime-proven Quick generation payload; Phase25E4/E5 transaction generation remains unchanged from 19.0.1.0.18.
- Added a complete Quick acceptance contract for the 55 exact active owned/side-effect registry slots produced by Quick Master + E4.
- Validate Quick, Reset Preview, Reset execution/verification, and Rebuild now run inside the exact Demo Company scope instead of depending on incidental browser/company context.
- Reset Preview and Reset share the same non-mutating owner-semantic checks for inventory stock/history, Fuel/Fluid reset states, PM completion evidence, Tire immutable evidence, Workshop references, Tickler/Tool/Assignment/Trip protected baseline children, and Purchase draft/cascade semantics.
- Reset Preview accumulates semantic blockers across the full Quick registry instead of stopping at the first failing row.
- Rebuild captures the pre-reset logical-key/binding revision map and proves exact logical-key stability plus +1 binding revision after deterministic regeneration.
- Demo Company creation uses the standard `install_demo=True` context and optional enrichment-complete marker to prevent Partner Autocomplete/IAP enrichment from turning demo generation into an outbound side effect.
- Preserved the 8/8 explicit deterministic sequence-independent Quick identities introduced in 19.0.1.0.17 and the full user/role semantic closure from 19.0.1.0.18.
- Authoritative technical truth: `fleetone(20260907-070214).md` (SHA-256 `c7972e92c7af36053af21fa1a89c1f953a152b4e24d9ebdf308daeed052ba38a`); this snapshot is byte-identical to the immediately prior supplied 20260907-062531 composite.
- Odoo runtime for Validate/Reset/Rebuild remains NOT_RUN until executed on the user's Windows instance.

## 19.0.1.0.18
- Full-path Quick relationship/security semantic closure after Windows runtime proved a Tickler Responsible role mismatch.
- Source Compatibility now requires `fleetone_tickler >= 19.0.2.0.2`, the bounded owner fix that honors Odoo implied Viewer membership.
- E4 validates all user-valued Quick payload fields before any owner create, including internal-user, Demo-company, and role requirements.
- PM Quick payload explicitly disables hidden `responsible_user_id` default dependence.
- No Quick cardinality, reset/rebuild, registry, atomicity, or predecessor ownership was redesigned.

## 19.0.1.0.17
- Replaced Quick sequence-dependent business identifiers with deterministic explicit identities for Fuel, Fluid, Tire, Tickler, Tool Inventory, Tool Assignment, Assignment, and Trip.
- Removed the Quick Tire dependency on the mutable/missing `fleetone.tire.code` runtime sequence while preserving the public `fleetone.tire.create()` owner path and FleetWise 15-character Tire ID limit.
- Added complete E4 15-bucket model/field source-contract closure and unknown-field rejection before transactional record creation.
- Source Compatibility now consumes the complete E4 Quick source-contract closure instead of validating only historically failed fields.
- Added regression/negative gates for mutable-sequence reintroduction, deterministic identity loss, field-closure loss, unknown-field gate loss, and Source Compatibility closure loss.


## 19.0.1.0.16 — Odoo 19 Purchase Order Line UoM Runtime Contract

- Bounded runtime correction for Generate Quick RPC failure: `ValueError: Invalid field 'product_uom' on model 'purchase.order.line'`.
- Changed only the Quick Purchase line payload field from legacy `product_uom` to the current Odoo 19 field `product_uom_id`.
- Hardened Source Compatibility to require the exact Quick Purchase line fields and verify `product_uom_id` targets `uom.uom`.
- Added negative mutation gates that reject reintroduction of `product_uom` and loss of the compatibility preflight contract.
- Preserved E4 transaction cardinality, Purchase owner create path, Phase7 atomicity, ownership/reset semantics, and all FleetOne predecessor addons.
- Runtime after this correction remains NOT_RUN until proven on the user Windows Odoo instance.

## 19.0.1.0.15 — Demo Safety Latch Readback / Failed-State Clarity
- Bounded correction for the operator-visible case where **Enable Demo Generation** was checked/saved but the Demo controller still appeared **Failed** after Source Compatibility.
- Proved there is no parameter-key mismatch: Settings and the runtime safety service both use `fleetone_demo.allow_generation`.
- Hardened Settings persistence with explicit `ir.config_parameter` write/readback verification after the standard Odoo `config_parameter` save path.
- Added live backend readback fields on the Demo Dataset form for Generate and Reset/Rebuild latches.
- Clarified that the red **NON-PRODUCTION DEMO DATASET ENGINE** banner is permanent safety guidance, not a live error message.
- Source Compatibility now reports the current backend Generate latch state in its message.
- A successful Source Compatibility check may recover an **empty** failed controller to Draft; it never masks a failed controller that still has active ownership-registry rows.
- Historical failure evidence remains retained for audit. Generator E4/E5, Foundation business data, reset adapters, and all predecessor addons are unchanged.
- Runtime upgrade/generation remains `NOT_RUN` until executed on the user's Odoo instance.

## 19.0.1.0.14 — Supplies Optional XML ID / Owner-Fallback Runtime Repair
- Bounded correction for Source Compatibility false negative `SOURCE_INCOMPATIBLE: xmlid:stock.stock_location_inventory`.
- Latest `fleetone_supplies` owner source proves that XML ID is optional: company configuration is preferred, then `env.ref(..., raise_if_not_found=False)`, then a `stock.location` Inventory/Loss search.
- Removed the optional Stock XML ID from Demo `CRITICAL_XMLIDS`; Source Compatibility keeps model/field contract checks and preflights the Supplies company configuration field.
- Quick E5 resolves Consumption Location with owner-equivalent precedence: company setting -> optional XML ID -> deterministic active Inventory/Loss search scoped to shared/Demo Company.
- Invalid explicit company configuration remains fail-closed. No internal stock location is accepted as consumption.
- No predecessor addon, E4, Phase7 atomicity, Foundation, Quick Master, registry, reset/rebuild, Fuel or Fluid contract changed.


## 19.0.1.0.13 — Supplies Consumption Location Runtime Repair
- Bounded Generate Quick repair for `Consumption Location must be an active Inventory/Loss location.`
- Runtime progression proves Fluid validation and Inventory Transfer creation were reached; the failure occurs when E4 creates the Draft `fleetone.supplies.tx`.
- Latest Supplies owner source requires `consumption_location_id` to be an active `stock.location` with `usage="inventory"`.
- Quick E5 previously passed `stock_b`, which is intentionally an internal FleetOne Inventory source location and therefore invalid as a consumption destination.
- Quick now resolves the exact source-supported Odoo Stock reference `stock.stock_location_inventory`, validates active/usage/company semantics, and passes it to the Supplies header.
- Source Compatibility now preflights `stock.location` fields plus the canonical Inventory/Loss XML ID semantic contract before DOMAIN_PAYLOAD.
- No new Stock location is fabricated, no predecessor constraint is weakened, and no reset surface is added.
- E4, Phase7 atomicity, Foundation, Quick Master, registry/reset/rebuild, Fuel/Fluid corrections, and predecessor addons remain unchanged.

## 19.0.1.0.12 — Fluid Meter Policy Runtime Repair
- Bounded Generate Quick repair for `A Unit Meter is required for this Fluid Type/company policy.`
- Latest Fluid owner source proves meter validation is OR-based: `fluid_type.meter_required` OR `company.fleetone_fluid_require_meter`. Both default True.
- Quick Demo Company now explicitly disables the Fluid meter requirement and reusable Foundation validation enforces the retained policy.
- Quick Fluid Type now explicitly uses `integration_mode=external` with `meter_required=False`, matching the owner-supported external/non-stock smoke path.
- Quick Fluid Ticket remains `inventory_mode=external`, now with deterministic `external_unit_cost=12.50`; it still reaches Validated only through frozen E4 `action_validate()`.
- Source Compatibility now preflights the Fluid Type model, Fluid company policy, external/no-meter fields, and external selections before DOMAIN_PAYLOAD.
- E4, Phase7 atomicity, registry/reset/rebuild, company-scope service, and all predecessor addons remain unchanged.

## 19.0.1.0.11 — Reset-Safe Fuel Source Contract Runtime Repair
- Bounded Generate Quick repair for `Manual/Pump-import Fuel Tickets require a managed Fuel Tank.`
- Latest Fuel owner source proves `source_kind=manual` and `pump_import` require a managed Tank, while `external_vendor` is the canonical source-supported path that does not require a Tank.
- Quick deliberately uses `external_vendor` rather than creating/activating a managed Tank, because Tank activation can create owner-controlled Inventory Profile side effects and would enlarge the fully-resettable Quick ownership surface.
- Quick Demo Company is created with `fleetone_fuel_require_meter=False` and Foundation validates that retained policy; Quick Fuel Type also explicitly sets `require_meter=False`. This closes both sides of Fuel's OR-based meter requirement without creating Meter evidence only to satisfy a smoke transaction.
- Both Quick Fuel Tickets carry deterministic non-negative `external_unit_cost` values.
- Fuel #1 remains Draft; Fuel #2 still reaches Validated only through `action_validate()` in frozen E4; no Fuel Ticket is Posted.
- Source Compatibility now preflights the Fuel Type meter-policy fields, Fuel Ticket external-vendor fields, and the `external_vendor` source-kind selection before DOMAIN_PAYLOAD.
- E4, Phase7 atomicity, Foundation, company scope, registry, reset/rebuild, and all predecessor addons remain unchanged.

## 19.0.1.0.10 — Fuel Driver / HR Employee Actor-Bridge Runtime Repair
- Bounded Generate Quick repair for `Driver must belong to the Fuel Ticket company.`
- Latest source proves `fleetone.fuel.ticket.driver_id` points to `hr.employee`, while E5 incorrectly supplied the numeric ID of `fleetone.driver`.
- E5 now uses reusable Foundation anchor `FND-DRIVER-EMPLOYEE-A` for Fuel Ticket `driver_id` and retains `FND-DRIVER-A` for workflows whose field really targets `fleetone.driver`.
- Added an explicit Quick actor-bridge invariant checking Demo Company consistency and Driver → HR Employee linkage before E4 transactions start.
- Source Compatibility now verifies the Fuel/Driver relation comodel contracts before DOMAIN_PAYLOAD.
- E4, its 15 bucket cardinalities/lifecycles/registry semantics, Phase7 atomicity, Foundation data creation, reset/rebuild, and predecessor addons are unchanged.

## 19.0.1.0.9 — Odoo ORM Reserved `_register` Runtime Repair
- Bounded Generate Quick repair for `TypeError: 'bool' object is not callable` at the first E4 ownership registration.
- Root cause: `_register` is an Odoo ORM model registration flag, so using `_register()` as a helper collides with framework metadata at runtime.
- Renamed only the E4 technical helper to `_register_demo_record()` and updated every exact registry call-site consistently.
- Preserved all 15 E4 buckets, owner lifecycle methods, logical demo keys, ownership types, delete strategies/priorities, side-effect provenance, Phase7 atomicity, E5, Foundation, registry service, reset/rebuild, and predecessor addons.
- Added deterministic static/negative/runtime-contract coverage preventing reintroduction of the reserved helper name.

## 19.0.1.0.8 — Tire Definition Required-Field Runtime Repair
- Bounded Generate Quick runtime repair for missing required `fleetone.tire.definition.size`.
- Quick Tire Definition now explicitly supplies all source-required semantic fields: size, application, tread UoM, and distance UoM, plus deterministic tread/life values.
- Source Compatibility now preflights the Tire Definition required-field contract before DOMAIN_PAYLOAD.
- Added negative mutation guards for Tire Definition size/required selection loss and preflight contract loss.
- No Phase7/E4/E5/Foundation/company-scope/clock/registry/reset/rebuild/predecessor architecture change.

## 19.0.1.0.7 — Odoo 19 Product UoM Runtime Repair
- Bounded Generate Quick runtime repair for `ValueError: Invalid field 'uom_po_id' in 'product.product'`.
- Removed the legacy purchase-UoM field from Quick Product creation; Odoo 19 uses `uom_id` as the product UoM contract.
- Added `product.product` field compatibility preflight before DOMAIN_PAYLOAD.
- Added negative mutation guards against reintroducing `uom_po_id` and losing Product preflight fields.
- No Phase7/E4/E5/Foundation/registry/reset/rebuild/predecessor architecture change.

## 19.0.1.0.6
- Bounded Odoo 19 runtime repair for Quick standard Stock warehouse bootstrap.
- Corrected the false assumption that every new company automatically receives a warehouse in Odoo 19.
- Reusable Foundation now creates one canonical Demo Company warehouse through `stock.warehouse.create()`, allowing Stock to own locations, picking types, routes, rules, and sequences.
- Added `FND-STOCK-WAREHOUSE` as a retained Foundation anchor so Quick Reset/Rebuild never deletes the warehouse.
- Added runtime-source compatibility checks for critical Odoo 19 warehouse fields and Foundation warehouse integrity validation.
- No Phase7 atomicity, E4, E5, Quick Master Generator, registry/reset/rebuild, or predecessor addon business logic was changed.

## 19.0.1.0.5
- Bounded runtime repair for `AttributeError: FleetOneDemoClockValue has no attribute with_env` during Quick Foundation company-scope activation.
- Added an explicit `FleetOneDemoClockValue.with_env(env)` value-object contract that rebuilds the clock from the same Dataset in the target Odoo environment.
- Preserved deterministic Reference Date and seed semantics while allowing Quick/Full orchestration to continue in the controlled Demo Company scope introduced in 19.0.1.0.4.
- No Foundation workflow, Phase7 atomicity, E4, E5, registry, reset/rebuild, security rule, or predecessor addon is changed by this repair.
- Added static validation, negative mutation coverage, and a prepared Odoo regression test for clock environment rebinding.

## 19.0.1.0.4
- Bounded runtime repair for the proven `res.partner company` AccessError after creating PT Nusantara Logistics Demo.
- Added controlled Demo company-scope service: standard current-user Allowed Companies enrollment plus Odoo `with_company()`, with no sudo bypass.
- Propagated the scoped environment into Quick before frozen E5 and into Sales/Full/Training enterprise master generation.
- Preserved Phase7 atomic rollback; failed generation rolls back the transient Demo Company and current-user company enrollment together.
- Extended Source Compatibility, static validation, negative mutations and prepared tests for the company-scope contract.


## 19.0.1.0.3
- Bounded runtime repair for `KeyError: fleetone.demo.clock` during Generate Quick.
- Root cause: `models/demo_clock.py` existed and defined the deterministic AbstractModel, but `models/__init__.py` did not import the module, so Odoo never registered it.
- Added the missing explicit `from . import demo_clock` import; no predecessor addon was changed.
- Hardened Source Compatibility to verify the local `fleetone.demo.clock.for_dataset` runtime contract before business payload mutation.
- Hardened static validation so every `models/*.py` module must be imported and the deterministic clock model/method contract must exist.
- Added negative mutation coverage for clock import, model, method, and internal preflight loss.
- Foundation, E4, E5, registry, reset/rebuild and dataset operation business logic remain unchanged.
- Odoo runtime Generate Quick for 19.0.1.0.3 remains NOT_RUN until executed on the user's instance.

## 19.0.1.0.2
- Bounded Settings reachability correction after runtime evidence showed the safety latches were not visible from canonical FleetOne Settings.
- Moved `NON-PRODUCTION Demo Safety` from a sibling `app name="fleetone_demo"` into the existing FleetOne Settings app via `//app[@name='fleetone']`.
- Preserved both safety parameters and backend fail-closed behavior; defaults remain False.
- Added static/negative gates for canonical Settings anchor, sibling-app regression, System Administrator scope, and both latch fields.
- Generator, Foundation, Phase25E4, Phase25E5, registry, reset/rebuild business services, data/security contracts, and all predecessor addons are unchanged.
- Odoo runtime upgrade for 19.0.1.0.2 remains NOT_RUN until executed on the user's instance.

## 19.0.1.0.1
- Runtime/UI discoverability correction after successful Odoo activation.
- System Administrators can discover the canonical FleetOne → Configuration → Demo Dataset menu.
- Added explicit Quick workflow labels: Source Compatibility → Generate Quick → Validate Quick → Reset Preview → Reset Quick → Rebuild Quick.
- Added the previously missing governed Reset confirmation action and Preview → Confirmation continuation.
- Preserved Phase22 destructive authority: Reset/Rebuild still require explicit Demo Dataset Manager membership plus the destructive latch and typed confirmation.
- Demo Viewer implies only Odoo Internal User; no FleetOne functional role is inherited. The canonical Demo Dataset menu additionally allows System Administrator visibility when the FleetOne parent menu is already available.

## 19.0.1.0.0 — 2026-09-01

- Direct full corrected build of `fleetone_demo` from the latest FleetOne composite.
- Official #1–#40 post-stack manifest; no Core247 dependency.
- Demo Dataset Control Center, explicit ownership registry, generation log and PASS/WARN/FAIL/GAP validation evidence.
- Source compatibility preflight and deterministic Reference Date/seed clock.
- Reusable Quick Foundation, stable logical-key rebind, Phase7 atomic DOMAIN_PAYLOAD runtime.
- Phase25E4 exact Quick producer/reset adapters and Phase25E5 composite assembly.
- Reset Preview, fresh fingerprint/typed confirmation, Reset and deterministic Rebuild service.
- Source-backed Sales/Full/Training enterprise master spine with honest runtime-readiness GAPs.
- Odoo 19 security privilege hierarchy, professional Search/List/Form UI and Settings safety latches.
- Deterministic source validator, negative mutation guardrail and prepared Odoo runtime tests.

### Phase22 separation-of-duties correction

`Demo Dataset Manager` does **not** imply any FleetOne functional Manager role. Quick E4 continues to require its 13 explicit source-owner Manager roles; Source Compatibility reports any missing role before generation. The 19.0.1.0.1 upgrade uses exact `implied_ids` replacement so stale role escalation from 19.0.1.0.0 is removed.
