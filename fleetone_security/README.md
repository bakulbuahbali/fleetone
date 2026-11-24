# Release 19.0.2.1.0 (13 Oktober 2026)

Lihat `README_BATCH_ID.md` pada root paket untuk perubahan dan prosedur terbaru. Source/static validation dan 11 isolated logic tests telah dijalankan; runtime Odoo/PostgreSQL dan PDF belum dijalankan. Dokumentasi berikut dipertahankan dari source asal.

# FleetOne Security — Odoo 19 Community

`fleetone_security` is addon #2 in the FleetOne development order. It provides the security-policy foundation used by later FleetOne addons while leaving authentication and passwords to standard Odoo.

## Authoritative baseline

- Source baseline: the original active `fleetone_security` files supplied with FleetOne.
- Backup rule: every file whose **basename starts with character `0` is excluded** from the production baseline and final package.
- Functional blueprint: FleetWise Documentation Version 6, especially the Security Group and Security User forms.
- Predecessor: `fleetone_base` only. No later FleetOne addon is a dependency.
- Architecture: standalone FleetOne; no Core247 dependency.

The original active baseline contains 29 files, 12 model identities/extensions, 144 fields, 69 methods, 49 XML IDs, and 5 ACL IDs. The corrected addon preserves those contracts and adds Odoo 19 hardening plus enterprise UI/testing evidence.

## FleetWise mapping

FleetWise Security Group allows an administrator to define a group, restrict it by company/department/location, and configure function access including ALLOWED and READ ONLY behavior. FleetOne maps that intent to `fleetone.security.role` plus `fleetone.security.role.line`, while real enforcement remains Odoo-native: groups, ACLs, record rules, and backend method authorization.

FleetWise Security User maps to standard Odoo `res.users`. FleetOne stores role assignment and policy metadata around the standard user record; it does **not** duplicate Odoo login/password storage or claim that metadata booleans implement authentication by themselves.

## Main models

- `fleetone.security.role` — named role bundle, Odoo groups, company/department/location scope, user assignment.
- `fleetone.security.role.line` — human-readable access matrix metadata and group-mapping helper.
- `fleetone.security.access.review` — access-review workflow with snapshots, statusbar, progress, and controlled completion.
- `fleetone.security.access.review.line` — per-user review findings and approved role correction.
- `fleetone.security.audit.log` — immutable security audit evidence.
- `fleetone.security.audit.mixin` — reusable logging helper.
- `res.users`, `res.company`, `res.partner`, `fleet.vehicle`, vehicle service/contract logs — preserved original security extensions.

## Odoo 19 hardening

- Legacy `res.users.groups_id` usage was replaced with Odoo 19 `group_ids` and effective `all_group_ids` semantics.
- Legacy transitive-group/category compatibility code was replaced with `res.groups.all_implied_ids`.
- Both original `_sql_constraints` declarations were replaced by `models.Constraint` without changing their business invariant or error message.
- FleetOne Security groups never automatically imply Odoo Settings Administrator (`base.group_system`).
- Role assignment blocks privilege escalation to Settings Administrator unless performed by an actual Odoo Settings Administrator/superuser.
- Audit logs are immutable through normal ORM entry points.
- Access-review and security-policy state changes are protected by backend checks; hiding a button is never treated as security.
- Portal/public users receive no ACLs to FleetOne Security models and explicit deny rules are retained as defense in depth.
- Multi-company record rules restrict roles/reviews/audit evidence to allowed companies.

## Enterprise UI

The addon provides professional list/form/search views for Role, Role Matrix, Access Review, Review Line, and Audit Log. Access Review has a real statusbar and workflow actions. Role and Access Review forms use meaningful smart buttons. Their One2many lines have operational row buttons only where an actual backend method exists. Existing `res.users`, `res.company`, `res.partner`, and `fleet.vehicle` forms are extended instead of duplicated.

No decorative statusbar is added to records without a real workflow. Standard Odoo Fleet remains authoritative for the vehicle lifecycle statusbar.

## Compatibility

The original security category XML IDs are preserved on fresh install as aliases to canonical FleetOne Base categories through an idempotent Odoo 19 post-init hook, avoiding duplicate FleetOne category roots.

## Validation status

`python3 scripts/validate_manifest.py` performs source/static validation without importing Odoo or touching a database. The included Odoo tests are source-ready for the separate Windows runtime gate.

This source package has **not** been executed against the user's Windows Odoo database by ChatGPT. Therefore fresh-install, upgrade, post-install test, and production-runtime status remain separate gates.

