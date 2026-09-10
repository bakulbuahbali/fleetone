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






