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

