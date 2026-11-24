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

# FleetOne Enterprise Demo Dataset — 19.0.3.0.33

Runtime L7 evidence-density closure. Windows runtime v32 reached L7 without an owner Reporting exception, but the gate correctly remained fail-closed at `current_lines=1<5`. v33 preserves Reporting 19.0.2.0.3 and broadens L7 acceptance only through real owner-derived compliance/governance reports: Compliance, Vehicle License, Driver Credential, Documents, Insurance Policy, Contract, Violation, Alerts, Unit Overview and Driver Overview. L7 now requires at least 7 Done runs, 10 current lines, 3 source models, 3 categories, at least one exception and at least one non-exception. No threshold is weakened and no filler Reporting line is created.

Authoritative source SHA-256: `0a685dca7c5b2ac38879bb29e0ce5306dddc551592e1415de2e3fc0627953099`  
Governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`  
Runtime log SHA-256: `2824d36933e91b3334b918665d14cdb024b98832482c2af96d74057f07ff8fa1`  
Windows Odoo runtime acceptance for v33: NOT YET CLAIMED.


# FleetOne Enterprise Demo Dataset — 19.0.3.0.32

Runtime closure v32 consumes `fleetone_reporting 19.0.2.0.3`, which fixes delegated Vehicle License expiry ordering without changing L7 compliance semantics. Demo remains only the bounded orchestration consumer: L7 still requires compliance, vehicle-license, insurance-policy, contract, and alert owner evidence through the same shared Journey Engine.

# FleetOne Enterprise Demo Dataset

## 19.0.3.0.31 — L5 cross-domain analytical sufficiency closure
L5 now validates source-derived analytical evidence across Unit, Driver, Inventory, Tire, Cost, Fuel, Repair, Maintenance and Trip owner reports. It does not lower the fail-closed threshold or create filler records. Existing Dataset/Journey progress remains resumable under catalog `2026.09.21.MBM3`.

# FleetOne Demo — 19.0.3.0.30

Runtime closure v30 consumes `fleetone_reporting 19.0.2.0.2`, which fixes the L2 PM Due non-stored ORDER BY defect and the same-family Tire KPI live-field SQL defect. Source Compatibility refuses the older Reporting contract and verifies the owner safety methods before the L1-L8 reporting journeys continue.

Journey Catalog remains `2026.09.21.MBM3`; existing valid progress is reconstructed/preserved and execution resumes from the first non-PASS Journey.

# FleetOne Demo — Model-by-Model / Bounded-Journey Control Center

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


## 19.0.3.0.27 — AI Predictive owner-contract closure

Version `19.0.3.0.27` preserves Journey Catalog `2026.09.21.MBM3`, the shared Journey Engine, Execute Next 10 fail-closed behavior, and Journeys Progress.

The runtime-proven AI failure is closed at the owner boundary: Demo now requires `fleetone_ai_predictive >= 19.0.2.0.3` and preflights the AI service live-feature safety API before `domain.ai_predictive` can execute. Demo does not reimplement predictive feature logic and does not bypass the owner service.

Current runtime progress before this source repair: **41/51 PASS (80.39%)**, current **42/51 — AI Predictive Evidence**, **10 remaining**.

Latest supplied technical composite SHA-256: `b2e0932be40eb38e72ceca2e7853a0f6661997ae0686272b3da5b1b11e9ff19c`.  
Latest governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`.

## 19.0.3.0.26 — Alerts exact-source closure + Journeys Progress

Version `19.0.3.0.26` preserves Journey Catalog `2026.09.21.MBM3`, the shared Journey Engine, and Execute Next 10 fail-closed semantics.

The runtime-proven Alerts failure is closed by binding `domain.alerts` to one deterministic owner aggregate: `DEMO-CONTRACT-001` → `DEMO-CONTRACT-EXPIRY` → exact `fleetone.alert.event`. The Demo producer no longer accepts an unrelated same-company Contract Alert and no longer scans every Contract candidate with the broad rule runner. It invokes the fixed owner single-source adapter for the one deterministic Contract and validates the Event's company, rule, source identity, dedupe key, severity, due date, and lifecycle state before PASS.

The Control Center now exposes a **Journeys Progress** smart button. It shows `PASS / Total`, `Remaining`, percent complete, current Journey position/name/state, and READY/PARTIAL/BLOCKED/FAILED/WAITING counts. Clicking it opens the active catalog with Not PASS filtered by default.

Current package build: **19.0.3.0.26**.

Latest supplied technical composite SHA-256: `ae14d7a71e865c32dbdbd225dedacd7c688b8bc75214a587bc7f5b0ec1499faf`.  
Latest governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`.  
Latest Windows runtime log SHA-256: `8ea7c313fbc66dd8764b1ddd3710a301e709fa00b1397084ef51dd885cf98803`.

# FleetOne Demo — Model-by-Model / Bounded-Journey Control Center

## 19.0.3.0.25 — canonical PM Repair Code / Recall contract closure

Version `19.0.3.0.25` preserves Journey Catalog `2026.09.21.MBM3`, the shared Journey Engine, and Execute Next 10 fail-closed semantics. The runtime-proven Recall failure is closed as a PM/Repair/Recall owner-contract family: `QUICK/MASTER/PM-REPAIR-CODE` is canonically bound to `fleetone.pm.repair.code`, Recall no longer references the non-existent parallel `fleetone.repair.code` model, and no broad/global Repair Code fallback is permitted.

Recall owner evidence is now relationship-specific. `DEMO Recall E001` must resolve uniquely inside the Demo Company and match the Enterprise Hero-E vehicle model/manufacturer, the canonical `DEMO-PM-CHECK` PM Repair Code, and `action_type=repair_order`. Existing deterministic drift may reconcile only while the Recall owner workflow still permits identity edits (`draft` / `ready`); once action generation has started, drift remains fail-closed. A subject match alone can no longer satisfy Journey validation.

Current package build: **19.0.3.0.25**.

Latest supplied technical composite SHA-256: `1340bde2c39962ea0501324c92121e942dfeee2ba17767946e8a6e6efd93db6b`.  
Latest governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`.  
Latest Windows runtime log SHA-256: `7b4af2726d9d6f59655618be8e26c5f3b90841a8536d5873a80996bdc1257971`.

# FleetOne Demo — Model-by-Model / Bounded-Journey Control Center

## 19.0.3.0.24 — Repair / Workshop owner-contract closure

Version `19.0.3.0.24` preserves Journey Catalog `2026.09.21.MBM3`, the shared Journey Engine, and Execute Next 10 fail-closed semantics. The runtime-proven Repair failure is closed as a maintenance-family contract: Inside Repair evidence now binds explicitly to the canonical `NLD-WS` Workshop Location, Workshop consumes that exact Repair aggregate, and Maintenance History synchronizes only that deterministic Repair instead of every company Repair Order. Existing deterministic Draft Repair evidence may reconcile only its Workshop Location through the owner model; ambiguous, non-Draft, wrong-company, wrong-location-type, or wrong-site evidence remains blocked.

Current package build: **19.0.3.0.24**.

Latest supplied technical composite SHA-256: `dc1df5d2f2dd8f0a3c3d037cf42585820aafddd14380c6c68d87607c1c047672`.  
Latest governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`.  
Latest Windows runtime log SHA-256: `03fbf3f4834a5f0d7abf40d7d1f84643e03d8bccc48ca27c3ec4dde22af2be4c`.


# FleetOne Demo — Model-by-Model / Bounded-Journey Control Center

## 19.0.3.0.23 — one-to-one Quick-group legacy adoption / Tire-family closure

Version `19.0.3.0.23` preserves Journey Catalog `2026.09.21.MBM3`, the one shared Journey Engine, and **Execute Next 10** fail-closed semantics.

The runtime-proven Tire blocker is closed as a transaction-family contract, not a one-record patch. Enterprise one-to-one reuse for **Inventory, Purchase, Tire, PM, Tickler, Assignment, and Trip** now resolves one complete canonical Quick-owned aggregate before any owner `create()`. The owning Quick Dataset must be unique, belong to the same Demo Company, retain the exact expected registry slots/model keys/ownership shape, remain outside reset lifecycle, and still validate against its own deterministic Quick payload and baseline workflow semantics. Valid targets are bound to the current Enterprise Dataset as `reference_only`; ownership is never stolen or mutated.

If no canonical foreign Quick group exists, v23 performs an exact collision preflight on the owner business identity before creation. Existing unowned, partial, non-canonical, or ambiguously owned targets therefore fail closed with migration evidence instead of surfacing as a PostgreSQL unique-constraint error. Tire specifically validates all four `QUICK/TIRE/01..04` records as unmounted Inventory baseline evidence before adoption.

Current package build: **19.0.3.0.23**.

Latest supplied technical composite SHA-256: `0f359151018fa14b5da4765ed6adc7c291c4f810cabbd80f9a8427ceaaf9c786`.  
Latest governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`.  
Latest Windows runtime log SHA-256: `69c707afc592390321f22eeaaa286a6c6eb056aa1ad2957cab8c7958fa64325e`.

# FleetOne Demo — Model-by-Model / Bounded-Journey Control Center

## 19.0.3.0.21 — provenance-gated legacy semantic reconciliation

Version `19.0.3.0.21` preserves the authoritative FleetOne dataset on Journey Catalog `2026.09.21.MBM3`, one persistent Journey Registry, and one shared execution engine. Execute Current, Execute Next, **Execute Next 10**, Generate Full, reconciliation, validation, reset and rebuild continue to operate on the same Dataset intent.

The v21 runtime closure completes the split-domain reuse contract introduced in v20. An exact deterministic legacy record is no longer limited to “identical = ADOPT” or “different = FAIL”. If semantic drift is confined to an explicit owner-safe field set and historical Demo ownership is proven, the record is **RECONCILED** through normal owner authority. Deterministic identity and company never change; ambiguous evidence, foreign active Dataset ownership, missing provenance, unsupported field drift, or unsafe workflow state remains blocked.

For Fuel and Fluid, mutable business values are reconciled only through the owner lifecycle (`action_reset_to_draft()` before mutation when required, then `action_validate()` for a Validated target). Transfer and Supplies use their owner reset-to-draft lifecycle where applicable. Tool Inventory and Tool Assignment remain strict adopt/create. No workflow state is directly written, no owner mutation uses `sudo()`, and no scope is reduced.

Current package build: **19.0.3.0.21**.

Latest supplied technical composite SHA-256: `b7d90c10290eba41be67acdd98ae1e708affdfb580104675f529780af344eb6b`.  
Latest governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`.  
Latest Windows runtime log SHA-256: `d0da880fa465d92f779cad707f88a441286d598ddc7d07e6c6c26ad6012957bf`.

## 19.0.3.0.20 — deterministic Enterprise split-domain adoption

When Enterprise reuses a Quick transaction family, Fuel/Fluid, Transfer/Supplies and Tool Inventory/Tool Assignment are executed as independent bounded Journeys. Before owner `create()`, each slice resolves its exact deterministic business identity inside the Demo Company. A single semantically matching legacy/Quick record is adopted as `reference_only`; ambiguous, drifted, or foreign-Dataset-owned evidence blocks. Only a proven missing identity is created through the normal owner model/API. `Execute Next 10` is unchanged and remains fail-closed over the shared `execute_key()` engine.


Version `19.0.3.0.20` keeps the authoritative FleetOne demo dataset on one deterministic Journey Registry and one shared execution engine. Existing valid demo progress is reconciled from database reality; it is not discarded when the execution architecture is upgraded.

The Control Center exposes Validate Source Contract, Reconcile Existing Dataset, Execute Current, Execute Next, Generate Full, Validate Dataset, Reset Preview, Reset Dataset and Rebuild Dataset. `Generate Full` is not a second generator: it iterates the same journey execution path used step-by-step.

Quick preserves the proven 54 owned/side-effect + 20 Foundation reference contract. MBM3 maps all 34 downstream Enterprise domains plus L1–L8 reporting gates to implemented bounded producers. Version 19.0.3.0.12 closed the runtime-proven Components producer no-op and replaced the remaining non-Quick no-op fallback with explicit owner-domain producers. Version 19.0.3.0.13 closed the Component Template PM interval owner constraint, 19.0.3.0.14 closed owner-sequence fallback collisions, and 19.0.3.0.16 closes the Demo Registry Selection contract exposed by that sequence preflight. Fail-closed validation remains mandatory: a handler call alone never marks a Journey PASS.

See `docs/FLEETONE_DEMO_MODEL_BY_MODEL_ARCHITECTURE.md` and `docs/FLEETONE_DEMO_JOURNEY_TRACEABILITY_MATRIX.md`.

Historical v19 package build: **19.0.3.0.19**.

Runtime closure 19.0.3.0.19 makes Enterprise bounded Journeys reuse Quick transaction producers safely without entering a Quick-only Foundation bootstrap. `_quick_context()` now uses Dataset-aware `bootstrap_for_dataset()`. Enterprise support masters are resolved from the current Dataset, adopted only as a complete exact 23-record set using `reference_only`, or created deterministically when no reusable set exists; partial/ambiguous evidence blocks fail-closed. Shared Quick aggregates are split for Fuel/Fluid, Transfer/Supplies, and Tool Inventory/Tool Assignment so a later Enterprise Journey never replays an already-PASS sibling domain. Execute Next 10 remains bounded fail-closed orchestration over the same `execute_key()` engine.

Runtime closure 19.0.3.0.18 adds deterministic Demo-only Component lifecycle event display identities (`DEMO-CME-<serial>-<event_type>`) through the owner create chain and removes deprecated Odoo 19 `force_company` usage. Execute Next 10 remains fail-closed over the same shared Journey Engine.

Runtime closure 19.0.3.0.17 preserves the Dataset dual-company contract inside every custom Enterprise owner producer: Demo Company remains `env.company`, while both Demo Company and Dataset control company stay in `allowed_company_ids`. This closes the runtime-proven `fleetone.demo.record` create denial without broadening ACLs, changing record rules, or using sudo for Journey/business mutation.

The Control Center now provides **Execute Next 10**. It is bounded orchestration over the same `execute_key()` shared Journey Engine, stops at the first non-PASS Journey, and writes a downloadable JSON diagnostic attachment containing per-Journey metrics plus structured exception/traceback evidence. It never skips FAILED/BLOCKED/PARTIAL dependencies.
Runtime closure 19.0.3.0.16 binds every custom Enterprise owner workflow and its sequence preflight to the same authoritative Demo-company environment (`with_company` + `allowed_company_ids` + `force_company`). This closes the runtime-proven case where Component lifecycle records belonged to Demo Company but nested `next_by_code()` resolution still fell back to `New` under the operator company.
Runtime closure 19.0.3.0.16 aligns compatibility-sequence registry evidence with the actual `fleetone.demo.record` Selection contract: created retained infrastructure uses `retained_immutable / IMMUTABLE_RETAINED`; existing owner infrastructure remains `reference_only / REFERENCE_ONLY`. The validator now rejects any literal registry ownership/delete strategy outside the model-declared enum.
Runtime closure 19.0.3.0.16 aligns Demo-created compatibility-sequence evidence with the actual `fleetone.demo.record` Selection contract and validator-enforces every literal registry ownership/delete-strategy value across production model source.


19.0.3.0.8 closes the runtime-proven Full Enterprise `Demo Company — 'bool' object is not callable` failure. The root family is the Odoo ORM-reserved `_register` model metadata flag: `fleetone.demo.enterprise.profile` had reintroduced `_register` as a registry helper even though the same collision had previously been corrected in Quick E4. The Enterprise helper is now `_register_demo_record()` at every call site, and whole-addon validation rejects any future `def _register(` or `self._register(` under Demo models. The v0.7 provenance-gated retained-Company email reconciliation remains unchanged.

19.0.3.0.7 preserves the 19.0.3.0.6 Foundation adoption closure and adds bounded migration of the runtime-proven retained legacy Company email. A validated canonical `FND-COMPANY` carrying exactly the historical `office@nusantara-logistics.example.invalid` value is RECONCILED to `office@example.invalid`; unknown drift remains blocked. Journey metrics keep Created, Reconciled, and Adopted distinct.
### 19.0.3.0.4 Journey Journal Runtime Closure

Full Enterprise bounded execution now journals every `journey:<key>` through the finite Odoo Selection value `journey`, while preserving the exact key in the Generation Log `step` and Dataset current-operation evidence. This prevents Selection failures before a Journey producer executes and keeps model-by-model diagnostics explicit.


### 19.0.3.0.4 Immediate Journey Progress Propagation

Native Windows runtime on 2026-09-21 proved Journey 10 and 20 could PASS while Journey 30+ still displayed stale `WAITING` until another reconciliation cycle. The shared engine now reconstructs downstream state immediately after any Journey validates PASS. Existing valid legacy payloads are ADOPTED/PASS in dependency order, the first truly missing Journey becomes READY, and later dependants remain WAITING. The operator no longer needs a second Reconcile click merely to unlock the next Journey.

This build also persists the current execution's `created_count` before validation so CREATED vs ADOPTED metrics are correct in the same request.

### 19.0.3.0.2 Journey company-scope closure

Dataset-bound Journey reconciliation and per-Journey execution now establish the explicit Demo + control company scope before reading Foundation/owner records. This closes the runtime-proven `stock.warehouse` record-rule blocker without sudo, ACL broadening, or acceptance-time company enrollment. Company-scope failures are persisted as Journey BLOCK evidence and surfaced in the reconciliation notification.


# FleetOne Demo 19.0.1.0.32 — Reset Preview Planned-Action Contract Closure

**Latest technical truth:** `fleetone(20260910-012200).md` — SHA-256 `ca4b8f59c270519983e23fb3df25b5461c358cadc98742fb4b8db8f0620bf7c1`.  
**Master Prompt:** SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`.  
**FleetWise V6:** SHA-256 `c6779b431bdea8a105902211bb41b0bd117d6be214708e1f9b3ea13f1fe06024`.

## 19.0.1.0.32 runtime closure

Native Odoo v31 reached Rebuild Preview and failed before destructive execution because the Purchase fixed adapter emitted `owner_cancel_then_unlink` without that value being registered in `fleetone.demo.reset.preview.line.planned_action`. v32 closes the entire Preview action-vocabulary contract: the Selection includes the owner-cancel action, a runtime fail-closed vocabulary guard executes before transient-line creation, and the deterministic static validator cross-checks all literal Preview producer actions against the Selection domain.

Business generation remains frozen: **54 owned/side-effect slots = 47 created + 7 side effects**, **20 Foundation references**, **11 deterministic sequence-sensitive buckets / 16 direct records**, and **zero mutable production-sequence dependency**. E4/E5 generation payloads and all predecessor addons remain unchanged. Native Odoo v32 runtime is **NOT_RUN** until executed on the target database.

## 19.0.1.0.31 runtime closure

The v30 native Rebuild reached destructive execution and proved one missing owner-lifecycle contract: standard Odoo `purchase.order` rejects direct unlink of a Draft RFQ and requires cancellation first. v31 closes the complete Quick owner-action reset family rather than patching the error string. The fixed Purchase adapter now performs public `button_cancel()` → verifies `state == cancel` → exact registry-bound `unlink()`. Validate/Reset Preview check current write + unlink authority for the exact Purchase root, while Source Compatibility checks the required public reset methods for Purchase, Fuel, Fluid and PM without mutating business records.

The generated business payload is frozen: **54 owned/side-effect slots = 47 created + 7 side effects**, **20 Foundation references**, **11 deterministic sequence-sensitive buckets / 16 direct records**, and **zero mutable production-sequence dependency**. E4/E5 generation code and all predecessor addons remain unchanged. Static/source validation is PASS; the complete negative mutation suite is **168/168 PASS**; native Odoo runtime after v31 remains **NOT_RUN** until the target database executes it.

v29 native runtime proved Source Compatibility PASS and Generate Quick remained intact, but Validate Quick produced 16 PASS / 1 FAIL at `VALIDATE/QUICK-RESET-SEMANTIC-PREFLIGHT`: the dataset-owned `QUICK/MASTER/WORKSHOP-LOCATION` could not be unlinked. Full reset-root audit against the current composite proves this is structural, not a missing operator role: `fleetone.location` has no owner ACL with `perm_unlink=1`, while the remaining Quick created roots have an installed unlink authority path.

v30 corrects ownership truth instead of weakening predecessor security. `NLD-QWS` becomes reusable Foundation anchor `FND-LOC-WORKSHOP`; E5 references that anchor and no longer creates/registers a `fleetone.location` as Quick-owned. The canonical Quick payload is now **54 owned/side-effect slots = 47 `created_owned` + 7 `side_effect_owned`**, plus **20 Foundation references**. Total active Registry rows remain **74**. The 15 transaction buckets, E4 `2026.09.09.27E4`, deterministic identity closure **11 buckets / 16 direct records**, and mutable production-sequence dependency **0** are unchanged. E5 advances to `2026.09.09.30E5` because the Workshop master ownership/binding contract changed.

Upgrade migration `19.0.1.0.30` adopts an existing v29 `NLD-QWS` target into Foundation and converts the old Registry row from `created_owned / DIRECT_RESETTABLE` to `reference_only / REFERENCE_ONLY` in place. It does not delete or sudo-unlink any FleetOne business record. Source Compatibility now additionally verifies the invariant reset-root ACL capability of every Quick created root before generation; current-user role/company/rule readiness remains a separate Validate/Reset gate.


v29 follows a full-path audit of the v28 composite instead of patching another individual model error. The current user message reports that Source Compatibility still failed after upgrading v28, but the notification body itself was not present in the received message; therefore this build does **not** invent or claim an exact v28 traceback. The source audit found a broader architectural defect that can make Source Compatibility fail for reasons that are not source incompatibility.

In v28, Source Compatibility still mixed two different gates: (1) installed source/registry compatibility and (2) current runtime actor/reset authority. It called Quick current-record `unlink` readiness and current-user owner-role checks and first tried to make those checks work by rebinding to the Dataset Demo + control company context. That was still the wrong boundary. Phase-2 Source Compatibility must be invariant to the current web company selection, current Dataset payload, and current operator's destructive authority. Those are runtime-readiness concerns for Generate / Validate / Reset Preview / Reset / Rebuild.

v29 makes the boundary explicit and deterministic. `fleetone.demo.compatibility.service.source_contract_issues()` now evaluates only installed module/model/field/selection/method/XML-ID/security-contract/runtime-service structure plus the complete 15-bucket Quick source contract and deterministic-identity contract. It does not call `activate_for_dataset()`, inspect Dataset-owned business records, call `check_access("unlink")`, or test current possession of Quick owner roles. `run_preflight()` and `assert_compatible()` consume the same pure source contract.

Security is not weakened. Quick generation still calls the E4 producer's `_check_roles()` before owner creation. Dataset Validation executes `semantic_reset_issues()` after explicit Dataset company scoping, and that now composes the named `runtime_reset_authority_issues()` gate for current owner roles + exact unlink authority. Reset Preview, Reset, Verify Reset and Rebuild retain their existing explicit Demo + control company scope and fixed reset adapters.

The business payload remains frozen: E4/E5 contracts `2026.09.09.27E4` / `2026.09.09.27E5`, 15/15 prerequisite buckets, 11 sequence-sensitive buckets / 16 direct records, zero mutable production-sequence dependency, 55 active owned slots = 48 `created_owned` + 7 `side_effect_owned`, and 19 references.

- VERSION: `19.0.1.0.29`
- TECHNICAL TRUTH: `fleetone(20260909-063213).md` (SHA-256 `63e6b4cf6a493775da7ddc0e6eb823b9617ddd2cafea580701b18d9f9f8cfba6`)
- MASTER PROMPT: `FleetOne_MasterPrompt_DemoDataset_V2_REVISED(20260909-061034).md` (SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`)
- FLEETWISE V6: `FleetWiseDocumentation_Version6(20260909-061037).pdf` (SHA-256 `c6779b431bdea8a105902211bb41b0bd117d6be214708e1f9b3ea13f1fe06024`)
- ODOO 19 RUNTIME v29: `NOT_RUN`

# FleetOne Demo 19.0.1.0.28 — Source Compatibility Multi-Company Runtime Scope

v28 closes the complete Source Compatibility multi-company defect family exposed by the v27 native run. Quick's owner resetability checks were already correct, but Source Compatibility invoked them before rebinding the server environment to the Dataset's Demo + control companies. Because FleetOne owner record rules use `company_ids`, this surfaced as a cascade of `unlink_access` errors across Trip, Assignment, Tool Assignment, and potentially any other company-bound Quick root.

The correction is made once at the Source Compatibility boundary. When a Dataset already has its reusable Demo Company, Source Compatibility calls the existing `fleetone.demo.company.scope.activate_for_dataset()` service before Dataset-bound business-record probes and carries that scoped environment through compatibility evaluation. Fresh preflight still works before Demo Company creation. The path does not add companies to the user, does not `sudo()` owner records, does not weaken predecessor rules, and fails closed with a single `company_scope:` issue if the required Allowed Companies are genuinely unavailable.

The full-path audit confirms Validate, Reset Preview, Reset, Verify Reset, Rebuild, and confirmation RPC handoffs already use the same explicit Dataset company-scope contract. Therefore v28 changes Source Compatibility plus its static/runtime tests only; the Quick producer, E4/E5 payload, deterministic identity service, reset adapters, and company-scope service remain byte-identical to v27.

Deterministic business identity remains **11 sequence-sensitive buckets / 16 direct records**, with no mutable production-sequence dependency. Quick ownership remains **55 = 48 `created_owned` + 7 `side_effect_owned`**, with 19 references. Static validation PASS; 154/154 negative mutation classes PASS in bounded slices. Odoo runtime for v28 is NOT_RUN.

- VERSION: `19.0.1.0.28`
- TECHNICAL TRUTH: `fleetone(20260909-052813).md` (SHA-256 `f5e3af05fc6028dab734e09ac23e2c70676350f13b1840124bbd1731c7507108`)
- MASTER PROMPT: `FleetOne_MasterPrompt_DemoDataset_V2_REVISED(20260909-052327).md` (SHA-256 `fa902d03ced33b53caae6371ac23cfadc825e181ceb8fc3dae42c96989c84a5b`)
- FLEETWISE V6: SHA-256 `c6779b431bdea8a105902211bb41b0bd117d6be214708e1f9b3ea13f1fe06024`
- E4/E5 BUSINESS CONTRACTS: `2026.09.09.27E4` / `2026.09.09.27E5` (unchanged)

# FleetOne Demo 19.0.1.0.27 — Full-Path Deterministic Runtime Contract

This full replacement closes Quick deterministic identity behavior across the complete 15-bucket transaction path before another native run. The earlier eight-identity closure was not broad enough: Transfer and Supplies inherit their `name` sequence fallback from the FleetOne Inventory document mixin, while Odoo Purchase Order owns a `purchase.order` name-sequence fallback. v27 therefore treats **11 sequence-sensitive buckets / 16 direct records** as one fail-closed contract and supplies stable demo identities before owner `create()`.

The correction does **not** create/repair predecessor production sequences and does not bypass owner APIs. Stock warehouse infrastructure generated by `stock.warehouse.create()` remains retained Foundation owner evidence; Quick does not consume those infrastructure sequences as semantic business IDs. Ownership/reset truth is unchanged at **55 owned slots = 48 created + 7 side effects**, plus 19 references.

See `docs/FLEETONE_DEMO_DETERMINISTIC_IDENTITY_CONTRACT.md` for the exact 11-bucket matrix. Source/static validation and runtime acceptance remain separate; v27 Odoo runtime is NOT_RUN until the target instance executes it.

## 19.0.1.0.25 — Destructive-path company/RPC closure

The v24 runtime failure on **NLD Main Parts & Operations Warehouse** was not a request for the operator to manually switch companies. It exposed one shared acceptance-path defect: Foundation ownership validation could read the retained Demo Stock warehouse before the Dataset Demo Company had been activated. The same ordering existed in Reset Preview, Reset and Rebuild.

19.0.1.0.25 scopes the complete destructive lifecycle before Foundation/Stock reads and carries an explicit dual-company action context across modal RPC boundaries: Demo Company first for owner/Stock rules, Dataset control company retained for FleetOne Demo controller/registry rules. Both companies must already be in the current user's normal Allowed Companies; there is no sudo bypass or automatic acceptance-time enrollment. Reset Preview and Reset/Rebuild confirmation are materialized server-side with exact `res_id` values before the modal is returned.

The successful Quick generation payload remains frozen. The 55-slot ownership contract (48 created + 7 side effects), 19 references, fixed literal reset adapters, clean-reset Rebuild handoff and all eight deterministic sequence-independent identities are unchanged.

## 19.0.1.0.24 — Odoo 19 root-menu field contract correction

The dedicated **FleetOne Demo** application remains top-level. User runtime on v23 proved the upgrade failed before menu creation because the root `ir.ui.menu` record used the invalid field `groups_id`. Odoo 19 uses `group_ids`. v24 corrects the XML field, the prepared Odoo runtime test, and the deterministic validator as one menu-contract family. The validator now rejects any reintroduction of `groups_id` on the Demo root. Quick Generate/Validate/Reset/Rebuild business logic and deterministic identities are unchanged. Static validation passes and the negative/mutation suite is 129/129 PASS, including XML-field and prepared-runtime-test regressions.

## 19.0.1.0.23 — Dedicated FleetOne Demo application

The Demo Control Center is no longer nested under `FleetOne -> Configuration`. It is an explicit top-level **FleetOne Demo** application whose root opens Demo Datasets directly. The root `parent_id` is explicitly cleared during upgrade, so a historical nested menu cannot survive in `ir.ui.menu`. Demo Safety settings remain inside canonical FleetOne Settings; only the operational Demo Control Center moves.

# FleetOne Enterprise Demo Dataset — Odoo 19 Community

`fleetone_demo` is the **NON-PRODUCTION** post-stack demo/training engine for FleetOne.
It consumes the official FleetOne #1–#40 stack and never becomes a predecessor of a
functional FleetOne addon. `fleetone_maintenance_recall` remains an optional supplemental
workbench outside the official forty-add-on order and is never made the canonical Recall owner.

## Control Center

Create a Dataset, choose Quick / Sales / Full Enterprise / Training, set Reference Date and
seed, run **Source Preflight**, then **Generate** and **Validate**. Reset/Rebuild is guarded by
an explicit Demo Manager role, a fresh Reset Preview fingerprint and a destructive-action
configuration latch.

## Safety boundary

- production use is forbidden;
- generation is disabled by default (`fleetone_demo.allow_generation=False`);
- Reset/Rebuild is disabled by default (`fleetone_demo.allow_destructive_actions=False`);
- demo identities use `example.invalid`;
- no real outbound HTTP, webhook, mail or SMS is issued by this addon;
- no predecessor-private security token is imported or imitated;
- business lifecycle state is advanced through source owner methods where a workflow is used;
- destructive operations use explicit registry ownership and fixed reset adapters only.

## Determinism and ownership

Every Dataset has a Reference Date, deterministic seed, generator/source contract version and
stable logical keys. `fleetone.demo.record` differentiates created-owned, source-created
side-effect-owned, reference-only and retained immutable evidence. Quick uses reusable
Foundation anchors and is designed for exact Reset/Rebuild acceptance.

## Profile truth

Quick is the bounded fully-resettable runtime smoke profile. Sales, Full and Training build the
source-backed enterprise master spine and disclose owner-runtime readiness gaps rather than
forging Reporting/KPI/Dashboard/AI evidence. Final readiness is therefore a runtime acceptance
question, never inferred from source-static validation.

See `docs/` for the Enterprise Guardrail, capability/ownership/state/profile/readiness matrices,
client storyboard and runtime procedure.

## Quick Control Center workflow (19.0.1.0.2)

Canonical Control Center path: **FleetOne Demo → Demo Datasets**. The top-level **FleetOne Demo** application also opens the Dataset list directly.

For Quick profile the form header exposes the acceptance sequence directly:
**1. Source Compatibility → 2. Generate Quick → 3. Validate Quick → 4. Reset Preview → 5. Reset Quick → 6. Rebuild Quick**.

System Administrator may run Source Compatibility, Generate, and Validate after arming **Enable Demo Generation**. Reset/Rebuild intentionally require explicit **Demo Dataset Manager** membership in addition to **Enable Reset / Rebuild** and exact typed confirmation.

### Demo Safety Settings

The two fail-closed safety latches are exposed inside the canonical **FleetOne → Configuration → Settings** application, under **NON-PRODUCTION Demo Safety**. The addon does not create a separate/sibling Demo Dataset Settings app. Only System Administrator may change these latches.

### Phase22 separation-of-duties correction

`Demo Dataset Manager` does **not** imply any FleetOne functional Manager role. Quick E4 continues to require its 13 explicit source-owner Manager roles; Source Compatibility reports any missing role before generation. The 19.0.1.0.1 upgrade uses exact `implied_ids` replacement so stale role escalation from 19.0.1.0.0 is removed.
## Runtime repair 19.0.1.0.3

Generate Quick requires the deterministic `fleetone.demo.clock` AbstractModel. The module now explicitly imports `models/demo_clock.py`, and Source Compatibility checks this internal runtime service before starting the atomic business payload.


## Runtime repair 19.0.1.0.4

Quick and Enterprise company bootstrap now uses an explicit controlled multi-company scope. After the Demo Company is created inside `DOMAIN_PAYLOAD`, the current generation user is enrolled through a normal `res.users.write()` record (never `env.user` sudo semantics), then the remaining company-bound payload runs through Odoo `with_company()`. Any later payload failure rolls the enrollment back with the same Phase7 savepoint. No predecessor company/partner record rule is weakened.
## Runtime correction 19.0.1.0.5 — Deterministic clock environment rebinding

The deterministic clock returned by `fleetone.demo.clock.for_dataset()` is a Python value object, not an Odoo recordset. It now exposes an explicit `with_env(env)` contract so Quick and enterprise generation can preserve the same Reference Date/seed while continuing inside the controlled Demo Company environment. This is an internal runtime repair only; Phase7, E4, E5, registry, reset/rebuild and predecessor ownership are unchanged.



## Runtime repair 19.0.1.0.6 — Odoo 19 Stock warehouse bootstrap
Odoo 19 does not auto-create a Stock warehouse for each newly-created company. The reusable Quick Foundation therefore creates one canonical Demo Company warehouse through the standard `stock.warehouse.create()` owner API, anchors it as `FND-STOCK-WAREHOUSE`, validates its stock location and receipt/internal/delivery operation types, and retains it across Quick Reset/Rebuild.

## Runtime repair 19.0.1.0.7 — Product UoM contract
The Windows Odoo 19.0.20251214 runtime proved that `uom_po_id` is not a field on `product.product`. Quick Product creation now uses only the canonical `uom_id` field and Source Compatibility preflights the exact Product field contract before generation. This is a bounded Quick Master contract repair; Phase7 atomicity, E4, E5, reusable Foundation, registry, Reset/Rebuild, and predecessor addons remain unchanged.



## Runtime repair 19.0.1.0.10 — Fuel Driver / HR Employee bridge

Quick now respects the source-level dual actor model: FleetOne operational records use `fleetone.driver` where declared, while `fleetone.fuel.ticket.driver_id` specifically stores `hr.employee`. The reusable Foundation already owns both linked anchors. E5 maps Fuel to the HR Employee anchor and validates company/link consistency before E4 transaction creation. Source Compatibility preflights this relation contract.



## Runtime compatibility note — 19.0.1.0.14
Quick Supplies does not require the optional Odoo XML ID `stock.stock_location_inventory`. Consumption Location resolution honors FleetOne Supplies company configuration first, then the optional standard XML ID, then an active Inventory/Loss location search compatible with the Demo Company.


## Runtime/UI safety readback correction 19.0.1.0.15

FleetOne Settings now explicitly writes and verifies the two Demo safety parameters, while the Dataset form displays the exact backend latch values used by Generate/Reset/Rebuild. The permanent red NON-PRODUCTION banner is guidance only; Source Compatibility status and the backend latch readback are the live indicators. A successful preflight can return an empty failed controller to Draft without erasing retained historical failure evidence.
## Runtime correction 19.0.1.0.16 — Odoo 19 Purchase Order Line UoM

The Quick purchase prerequisite now uses the source-backed Odoo 19 field `purchase.order.line.product_uom_id`. The removed legacy payload key `product_uom` caused Odoo 19 to fail before line creation. Source Compatibility now preflights the Purchase Order Line fields and the `product_uom_id -> uom.uom` relation so this drift fails before business generation.


## Runtime correction 19.0.1.0.17 — Quick dependency closure

Quick no longer depends on mutable production sequences for Fuel, Fluid, Tire, Tickler, Tool Inventory, Tool Assignment, Assignment, or Trip identities. The E4 producer now exposes a complete 15-bucket model/field contract, rejects unknown payload fields before transactional creation, and requires deterministic identities for sequence-backed Quick records. Source Compatibility consumes this full closure before Generate. The production `fleetone.tire.code` sequence remains owned by FleetOne Base; a missing runtime sequence is a separate database/configuration drift and is no longer allowed to make the deterministic Quick smoke path fail.
## 19.0.1.0.19 — Quick acceptance closure after Generate PASS

Quick generation is now frozen at the runtime-proven 19.0.1.0.18 business payload. The next mandatory acceptance path is treated as one deterministic contract, not four unrelated buttons. Validate, Reset Preview, Reset/Verify and Rebuild all rebind to the Dataset Demo Company; Quick requires the exact 55 active owned/side-effect registry slots and evaluates every known owner reset constraint before deletion. Rebuild proves the same logical-key set is restored with exactly one binding revision increment per owned slot.

Future fresh Demo Company creation also uses Odoo's demo-install context to suppress Partner Autocomplete/IAP enrichment. This preserves the NON-PRODUCTION side-effect firewall. The eight Quick identifiers that would otherwise consume mutable production sequences remain explicit and deterministic.



## 19.0.1.0.20 — Quick acceptance ownership truth

The successful Quick generator remains frozen. Validation now expects exactly **55** active owned/side-effect registry rows distributed as **48 `created_owned` + 7 `side_effect_owned`**. `standard.purchase.order.line` is explicitly a Purchase-root side effect and must remain `CASCADE_RESETTABLE` with exact parent/provenance evidence.

Direct Generate is allowed only into a clean Quick payload slot; active current/other Quick payloads are rejected before DOMAIN_PAYLOAD so deterministic business identities are never retried into the same Demo Company. Validate opens the current immutable Validation Evidence revision and stores blocking details on the Dataset.

The 8 sequence-backed direct Quick models continue to receive explicit deterministic identities; Quick does not depend on mutable production sequences for those identities.

## 19.0.1.0.21 — Reset → Rebuild handoff

Quick runtime acceptance has proven Source Compatibility, Generate and Validate through v20. The remaining sequence is now modeled as one lifecycle rather than independent buttons. After a clean standalone Reset, the same 55 owned logical slots remain as terminal audit evidence (`reset_deleted` for created roots, `cascade_deleted` for owner side effects). Rebuild explicitly accepts that **clean-reset** shape, verifies it without deleting twice, regenerates the frozen deterministic payload, rebinds every logical key at exactly the prior binding revision +1, and then requires exact Ready/PASS validation.

Rebuild also remains valid directly from an active generated payload; that mode performs its own governed Reset. Both modes use fresh fingerprints that include registry state and binding revision. The eight Quick business identities that historically could consume production sequences remain explicit and deterministic.



## 19.0.1.0.26 — Protected-child delete/access closure

The Quick destructive path is now preflighted as one fixed contract family rather than discovering ACL defects after confirmation. The six protected-child relations are Purchase Order/Line, Tickler/Event, Tool Inventory/Event, Tool Assignment/Event, Assignment/History, and Trip/Event. Every relation must retain its exact parent model and `ondelete=cascade`. Current-user unlink access is checked for every active Quick destructive root. Tickler additionally checks child Event unlink access because `fleetone.vehicle.tickler.unlink()` explicitly invokes the Event ORM unlink route; the other protected child families remain database-cascade semantics.

Source Compatibility, Reset Preview, and destructive execution consume the same closure. No predecessor private token or `sudo().unlink()` bypass is introduced. The Quick generator remains frozen: 15 buckets, 55 owned slots = 48 created + 7 side effects, 19 references, and all eight sequence-independent deterministic business identities remain unchanged.

## Phase N7 — Deterministic Navigation Reconciliation

The whole-stack FleetOne navigation is owned by `fleetone_base`. `fleetone_demo` owns only its Demo control-plane subtree and is attached to `fleetone_base.menu_fleetone_domain_admin`. Legacy v38 recovery menus are retired by stable XMLID during upgrade. No name-based or mutable-sequence menu reconciliation is used.


## Model-by-Model controller-state synchronization (19.0.3.0.9)

Successful bounded Journey execution projects the legacy Dataset controller to `generated` instead of preserving a stale `failed` value from an earlier Journey exception. Reconcile may heal that historical residue only when no real validation failure or active BLOCKED/FAILED Journey remains. `ready` is still owned exclusively by Validate Dataset.


## Runtime closure 19.0.3.0.10

Enterprise `RESET_UNSUPPORTED` registry rows are now **probeable but not deletable**. Journey reconciliation can validate exact registry targets such as `fleet.vehicle.model` without routing them into a destructive reset path. Controller `Failed` residue is reconstructed from current Journey and blocking validation evidence; recovered Journey failures return to `Generated`, while real validation blockers remain fail-closed.


## Runtime owner closure 19.0.3.0.14
Custom Enterprise owner generation now reconciles the source-proven sequence families it actually traverses; Component registry/event sequences are the runtime-proven trigger and the same bounded protection is applied to credential, repair/workshop, recall, payroll, violation, compliance, alerts, reporting, integration, mobile, and AI owner paths. This prevents owner fallback `New` identities from violating per-company uniqueness while keeping sequence numbers out of Demo deterministic business identity.

## 19.0.3.0.27 — AI Predictive owner contract
The Demo Journey continues to call the owner `fleetone.ai.service`; it does not duplicate or bypass AI feature extraction. Source Compatibility requires the owner-side live/non-stored feature safety contract introduced in `fleetone_ai_predictive 19.0.2.0.3`.
