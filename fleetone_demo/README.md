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
