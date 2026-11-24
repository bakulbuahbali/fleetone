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

# FleetOne Demo Security — 19.0.3.0.33

Runtime L7 evidence-density closure. Windows runtime v32 reached L7 without an owner Reporting exception, but the gate correctly remained fail-closed at `current_lines=1<5`. v33 preserves Reporting 19.0.2.0.3 and broadens L7 acceptance only through real owner-derived compliance/governance reports: Compliance, Vehicle License, Driver Credential, Documents, Insurance Policy, Contract, Violation, Alerts, Unit Overview and Driver Overview. L7 now requires at least 7 Done runs, 10 current lines, 3 source models, 3 categories, at least one exception and at least one non-exception. No threshold is weakened and no filler Reporting line is created.

Authoritative source SHA-256: `0a685dca7c5b2ac38879bb29e0ce5306dddc551592e1415de2e3fc0627953099`  
Governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`  
Runtime log SHA-256: `2824d36933e91b3334b918665d14cdb024b98832482c2af96d74057f07ff8fa1`  
Windows Odoo runtime acceptance for v33: NOT YET CLAIMED.


# 19.0.3.0.32 Reporting owner boundary

Demo does not bypass Reporting owner APIs, SQL safety, ACLs, record rules, or company scope. Source Compatibility requires Reporting 19.0.2.0.3 and its bounded delegated-date sorting contract before L1–L8 execution can continue.

# FleetOne Demo Security

## 19.0.3.0.31 analytical evidence boundary
L5 expansion is read/owner-report evidence only. It does not widen ACLs, add broad sudo mutation, change ownership, or create synthetic reporting-line filler.

# FleetOne Demo Security

## 19.0.3.0.30 Reporting owner contract

Demo does not bypass Reporting owner APIs. Source Compatibility requires `fleetone_reporting >= 19.0.2.0.2` plus the fixed owner methods for SQL-domain/order safety and KPI live evaluation. No ACL, record rule, company scope, or owner workflow is weakened.

# FleetOne Demo Security — v19.0.3.0.29 Addendum

Reporting generation remains owner-controlled. `fleetone_demo` requires `fleetone_reporting >= 19.0.2.0.1` and invokes only published Reporting actions. The owner correction performs typed relation projection and company-safe target validation; Demo does not fabricate Reporting lines, weaken normalized foreign keys, import private Reporting internals, or broaden predecessor ACL/record rules. Existing Dataset ownership and prior PASS progress are unchanged.

# FleetOne Demo Security — v19.0.3.0.27 Addendum

AI Predictive generation remains owner-controlled. `fleetone_demo` invokes the published `fleetone.ai.service` only; it does not import private AI tokens, mutate predecessor feature sources, or emulate AI scoring. Source Compatibility requires the owner live-feature safety API and minimum fixed AI version before Journey execution. No ACL, record rule, company scope, lifecycle authority, or predecessor ownership is widened.

# FleetOne Demo Security — v19.0.3.0.26 Addendum

Alerts generation remains owner-controlled and bounded. The Demo engine never directly creates or mutates `fleetone.alert.event`; it resolves the exact Demo rule/source identity and invokes the Alerts owner's fixed `_evaluate_single_source()` adapter. Existing unrelated Contract alerts are not accepted as evidence. Event mutation/reopen semantics remain owned by `fleetone_alerts`. No predecessor ACL, record rule, workflow state, or notification authority is weakened.

`Journeys Progress` is read-only control evidence. It computes progress only from the active Journey catalog and does not execute, reconcile, reset, or mutate owner business records. The smart button uses the existing Demo Viewer authorization boundary.

# FleetOne Demo Security — v19.0.3.0.25 Addendum

Recall migration resolution is deterministic and bounded. The Demo engine resolves only the current Dataset registry slot `QUICK/MASTER/PM-REPAIR-CODE` with expected model `fleetone.pm.repair.code`; it does not scan globally for an arbitrary repair code. Ambiguous Recall candidates remain blocked. Existing Recall identity fields are reconciled only while owner workflow permits changes (`draft` / `ready`); no workflow state is directly forced and no predecessor ACL or record rule is weakened.

# FleetOne Demo Security — 19.0.3.0.24

## v24 maintenance-family owner scope
Repair, Workshop and Maintenance History are now bound to one deterministic maintenance aggregate. The Demo engine resolves only the canonical Enterprise Workshop Location (`NLD-WS`), validates company/workshop semantics, and uses the Repair owner model for bounded Draft-only location reconciliation. Workshop cannot select an arbitrary/latest company Repair Order, and Maintenance History cannot bulk-sync unrelated company Repair Orders. Ambiguous or non-owner-safe evidence remains fail-closed. No predecessor ACL, record rule, workflow state rule, or Execute Next 10 authorization path is weakened.



# FleetOne Demo Security — 19.0.3.0.23

## v23 cross-Dataset Quick-group reuse
Foreign Quick-owned transaction evidence is read only for exact migration validation. The current Enterprise Dataset receives `reference_only` registry bindings only after canonical source ownership, company, fixed model keys, parent provenance, deterministic source payload and baseline lifecycle are proven. No foreign business record is mutated, re-owned, unlinked or workflow-advanced. Ambiguous/partial/unregistered collisions block before owner create.


Foreign active Demo ownership is never taken over or mutated during legacy migration. Reuse is limited to one canonical prior Quick owner in the same Demo Company and is validated against that source Dataset's own deterministic payload before `reference_only` adoption.

Reset Preview is cross-Dataset reference-aware: an owned record is blocked from destructive reset while another active Dataset references the same exact model/record. No predecessor ACL or record rule is weakened. Execute Next 10 remains shared-engine orchestration only.

# FleetOne Demo Security — 19.0.3.0.21

The legacy semantic reconciliation path is least-privilege and fail-closed. Bounded `sudo()` is permitted only to discover an exact deterministic owner record and historical Demo Registry provenance that can otherwise be hidden by record-rule projection. Before any mutation the record is re-browsed through the normal owner model under the Dataset-authorized company scope. Business fields are written without `sudo()`, deterministic identity/company are immutable, and workflow state is changed only through public owner lifecycle actions. Missing provenance, ambiguous candidates, active ownership by another Dataset, unsupported drift, or unsafe owner state blocks reconciliation.

No predecessor ACL or record rule is weakened by 19.0.3.0.21. Execute Next 10 remains a shared-engine orchestration action and does not add an authorization bypass.

# 19.0.3.0.20 deterministic legacy-adoption security addendum

Enterprise split-domain adoption uses technical elevation only for an exact read of one deterministic owner identity and for exact cross-Dataset ownership evidence. The search is constrained by owner model, Demo Company, and stable business identity; it never performs elevated owner mutation. A record actively owned by another Demo Dataset is blocked. Valid legacy evidence is registered `reference_only`, so the current Dataset does not acquire destructive ownership merely to avoid a unique-key collision. Normal owner `create()`/workflow execution remains non-sudo. Execute Next 10, company scoping, ACLs, record rules, and reset ownership semantics are unchanged.

# 19.0.3.0.19 Enterprise Quick-reuse security addendum

Enterprise bounded Journeys may reuse the Quick transaction context only through the Dataset-aware Foundation bootstrap. Reusable support masters are adopted only when the exact complete 23-record set resolves unambiguously; adoption is `reference_only`, so the Enterprise Dataset does not acquire delete ownership of records proven to belong to another Demo Dataset. Partial or ambiguous sets block. Split-domain producers continue through owner create/workflow methods and do not broaden ACLs, record rules, `sudo()` scope, allowed companies, or reset ownership.




## 19.0.3.0.8 reserved ORM metadata closure

The Enterprise generator no longer declares or calls `_register`, because Odoo reserves that name as model-registration metadata. Registry writes continue only through the existing `fleetone.demo.registry.service.register_exact()` contract via `_register_demo_record()`. This changes no ACL, record rule, ownership classification, company scope, or reset policy.

# 19.0.3.0.7 Retained Foundation semantic-reconciliation security addendum

The retained Demo Company may be changed only after the reusable Foundation itself validates and the exact `FND-COMPANY` anchor resolves to `foundation.company_id`. The bounded migration recognizes only the one runtime-proven historical email value and rewrites only the Company email to the canonical `office@example.invalid`. Any other email drift, Company identity drift, Country mismatch, or Foundation provenance ambiguity is blocked. The safety firewall is not widened, no `sudo()` is introduced, and Full Enterprise still does not acquire reset/delete ownership of the Foundation Company.

# 19.0.3.0.6 Reusable Foundation adoption security addendum

Full Enterprise may reuse canonical masters only through the validated reusable FleetOne Demo Foundation. Adopted records are registered as `reference_only`; Full Enterprise does not claim delete ownership of Foundation Company, Customer East, Yard, Customer East site, DemoMotors/Hauler 300, Driver A aggregate, or Hero A. Name-only or heuristic adoption is explicitly refused. The `@example.invalid` outbound safety firewall from 19.0.3.0.5 remains unchanged.

# 19.0.3.0.4 Model-by-Model progression addendum

Immediate downstream progress propagation reuses the already-authorized Dataset company scope and the same reconciliation metrics. It does not add `sudo()`, alter predecessor ACLs/rules, enroll new companies, or execute downstream owner mutations. State propagation is validation-only until the first READY journey is explicitly executed.


# 19.0.3.0.2 Model-by-Model security addendum
## 19.0.3.0.2 Journey reconciliation company scope

Reconcile Existing Dataset and Execute Journey use `fleetone.demo.company.scope.activate_for_dataset()` once a Dataset owns a Demo Company. The scope requires the Demo and control companies to already be authorized to the acting user and uses normal `allowed_company_ids`/`with_company()` semantics. It never sudo-bypasses owner records, never changes Allowed Companies during reconciliation, and persists a BLOCK diagnostic when the scope cannot be established.


`fleetone.demo.journey` is audit/control evidence scoped by `dataset_id.control_company_id`. Viewers read Journey evidence; Demo Managers and System Administrators have bounded create/write authority used through the engine. Backend `require_control_authority()` / `require_generation_authority()` remains authoritative; button visibility is not security. Journey evidence cannot be unlinked through ordinary ORM access.

The migration does not weaken predecessor ACLs or record rules. Existing owner APIs/workflows and ownership-aware Reset/Rebuild remain authoritative.

## 19.0.1.0.30 — Workshop Foundation ownership truth

`fleetone.location` remains protected exactly by predecessor FleetOne Base security; v30 does not add an unlink ACL, role escalation, record-rule bypass, or `sudo().unlink()`. The Quick Workshop Location is retained as reusable Foundation anchor `FND-LOC-WORKSHOP` and referenced by the disposable Quick payload. Upgrade migration changes only FleetOne Demo ownership/control evidence and retains the business record. Source Compatibility checks invariant installed unlink-capability for every remaining Quick created root, while current-user company/role/rule authority remains a Validate/Reset runtime gate.

## 19.0.1.0.29 — Source Compatibility is not an authorization bypass

v29 removes current-user/current-record destructive-readiness checks from **Source Compatibility only** because they are runtime authorization checks, not installed-source compatibility checks. This does not grant any additional permission. Generate still requires Demo generation authority and the E4 producer's exact source-owner roles before business record creation. Dataset Validation evaluates `runtime_reset_authority_issues()` after explicit Demo + control company scoping. Reset Preview, Reset, Verify Reset and Rebuild continue to enforce current-user owner security through fixed reset adapters and exact `unlink` access checks.

No predecessor ACL or record rule is modified, no FleetOne functional role is implied into Demo Manager, no company is silently added to Allowed Companies, and no `sudo()` is introduced for owner-record authorization. A later runtime readiness failure is therefore reported at the gate that can act on it rather than misclassified as `SOURCE_INCOMPATIBLE`.

## 19.0.1.0.28 — Source Compatibility Dataset company scope

Source Compatibility now uses the same explicit Dataset Demo + control company environment as Validate/Reset Preview/Reset/Rebuild before it probes current owned records for reset/unlink readiness. This is normal Odoo `allowed_company_ids` / `with_company()` scoping through the existing `fleetone.demo.company.scope` service. Both companies must already be authorized for the acting user. The compatibility layer does not add Allowed Companies, does not broaden FleetOne owner groups, does not change predecessor record rules, and does not use `sudo()` to bypass owner-record security. If the required Dataset scope cannot be established, compatibility fails closed with one `company_scope:` issue before owner-record probes.

## 19.0.1.0.24 — Odoo 19 menu group field

The dedicated top-level menu continues to be visible only to System Administrator and Demo Dataset Viewer. The Odoo 19 `ir.ui.menu` relation is `group_ids`; the invalid v23 spelling `groups_id` is forbidden by the static/negative guardrail. This is a navigation metadata correction only and does not broaden backend Generate/Validate/Reset/Rebuild authority.

## 19.0.1.0.23 — Dedicated root-menu security boundary

`FleetOne Demo` is a top-level control-plane menu with no FleetOne menu ancestor. System Administrator and Demo Dataset Viewer receive direct menu discoverability. This is navigation only: Generate/Validate remain backend-authorized, while Reset/Rebuild still require explicit Demo Dataset Manager authority, the destructive latch, fresh preview, and confirmation. Existing FleetOne functional roles are not broadened by this menu move.

# FleetOne Demo Security & Safety

## Roles

- **Demo Dataset Viewer** — reads Dataset, registry, Foundation, logs and validation evidence.
- **Demo Dataset Manager** — controls Demo control-plane Generate/Reset/Rebuild authority only; it does **not** imply FleetOne functional Manager roles. Quick E4 still checks its 13 explicit source-owner roles on the acting user.
- **Demo Dataset Auditor** — read-only evidence review.
- **System Administrator** — may create/control Datasets but destructive Reset/Rebuild still
  requires explicit Demo Manager membership.

Odoo 19 group organization uses `res.groups.privilege` + `privilege_id`. Direct legacy
`category_id` on `res.groups` is forbidden.

## Backend hard gates

UI visibility is not authorization. Generation and destructive latches are enforced by backend
services. Registry creation/rebinding is module-internal; user-supplied model names are never
executed. Reset dispatch is a fixed code allowlist. Reference-only records are never deleted.
Quick protected owner side effects are verified as exact parent cascades.

## UI discoverability correction 19.0.1.0.1

Menu visibility is not authorization. The canonical Demo Dataset menu is visible to System Administrators and Demo Viewers, while backend services remain authoritative. Demo Viewer implies only FleetOne Viewer for parent-menu reachability. Reset/Rebuild remain Demo Manager-only and require the destructive latch plus fresh preview/typed confirmation.

### Phase22 separation-of-duties correction

`Demo Dataset Manager` does **not** imply any FleetOne functional Manager role. Quick E4 continues to require its 13 explicit source-owner Manager roles; Source Compatibility reports any missing role before generation. The 19.0.1.0.1 upgrade uses exact `implied_ids` replacement so stale role escalation from 19.0.1.0.0 is removed.

## Settings reachability correction 19.0.1.0.2

`NON-PRODUCTION Demo Safety` is inserted into the existing FleetOne Settings app (`name="fleetone"`) and remains `base.group_system`-only. This changes UI reachability only; the backend generation/destructive latch checks remain authoritative and unchanged. No predecessor Settings file is modified.
## Quick acceptance security/scope closure 19.0.1.0.19

Validate, Reset Preview, Reset, Verify Reset and Rebuild must operate in the exact Demo Company scope already granted to the acting user. These paths never silently add a missing company to Allowed Companies. Reset/Rebuild still require explicit Demo Manager authority and the destructive latch; owner lifecycle methods additionally retain their source functional-role requirements.

Fresh Demo Company creation uses `install_demo=True` only for that owned Demo Company so automatic Partner Autocomplete/IAP enrichment cannot perform outbound enrichment during dataset creation. No global partner-autocomplete setting or predecessor security rule is weakened.



## 19.0.1.0.20 clean-slot and evidence safety

Quick generation fails closed when the current Dataset or another Quick Dataset still owns an active payload. This prevents deterministic company-unique identities from being retried into an occupied Demo Company. Validation evidence is immutable and the user action is pinned to the exact validation token produced by that run. No predecessor ACL, record rule, owner lifecycle guard, or private token is bypassed.



## 19.0.1.0.25 destructive acceptance company scope
Reset Preview, Reset and Rebuild use normal Odoo multi-company context, never sudo, to enable the Dataset Demo Company and control company together. Demo Company is first so Stock and owner record rules resolve against the correct operating company; the control company remains enabled so Demo controller/registry rules stay readable. Both companies must already be in the user's Allowed Companies. Modal actions carry this exact `allowed_company_ids` context across RPC boundaries.



### Enterprise retained-master reset boundary
Enterprise registry rows using `reset_unsupported` are probeable but not resettable. Exact identity/existence checks are allowed; unlink access, mutation preview, and reset execution remain fail-closed until an explicit owner-safe reset contract exists.


## Demo-company sequence boundary
Compatibility sequences created by the Demo engine are scoped only to the authoritative Demo company. Global and other-company owner sequences are neither rewritten nor reactivated. Multiple active sequences for the same owner code in the Demo company block generation rather than being guessed.

## Retained compatibility infrastructure
Demo-created owner compatibility sequences are registered as `retained_immutable` with the model-declared `IMMUTABLE_RETAINED` delete strategy. They are never broad-deleted by Demo reset. Existing owner sequences are reference-only. Registry enum values are statically validated against `fleetone.demo.record` before packaging.

## Historical 19.0.3.0.16 owner sequence context
19.0.3.0.16 attempted to combine `allowed_company_ids` with `force_company`. The September 24 runtime on Odoo 19 proved that `force_company` is deprecated/unsupported, so 19.0.3.0.18 removes that context key. Historical release notes remain evidence only and are not the current runtime contract.

## 19.0.3.0.17 dual-company owner execution

Custom Enterprise owner workflows execute with Demo Company as `env.company`, while `allowed_company_ids` retains the Dataset control company because `fleetone.demo.record` and controller rules are anchored to that control company. This is the same bounded dual-company scope already used by validation/reset/rebuild. The correction does not widen ACLs or record-rule domains. Execute Next 10 uses the same authorization gates as Execute Next; the JSON diagnostic attachment is also created in the same authorized operator context, without sudo.




## 19.0.3.0.18 Component lifecycle identity boundary

The Demo addon does not weaken Component ACLs or lifecycle authorization.  It enables a private Demo context only on the exact deterministic Component lifecycle recordset.  The `fleetone.component.event` extension supplies a deterministic display reference before delegating to the owner model `create()` chain.  Odoo 19 `force_company` is forbidden; Demo Company is selected with `with_company()` and the Dataset control company remains only in `allowed_company_ids` for authorized registry/control rules.

## AI owner boundary — 19.0.3.0.27
The Demo addon does not patch AI predecessor records or bypass `fleetone.ai.service`. It preflights the owner API/version and invokes it only inside the existing bounded Demo-company execution scope.




## v19.0.3.0.28 — final/reporting acceptance safety
Final validation never converts historical failure residue into a permanent execution block. Reporting evidence is generated only through fixed `fleetone_reporting` owner APIs and deterministic report codes; no registry-supplied model dispatch or production sequence identity is used. Dashboard acceptance uses three fixed safe source types and the owner refresh API.
