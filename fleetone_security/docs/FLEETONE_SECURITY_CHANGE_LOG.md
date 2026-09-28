
# Changelog

## 19.0.2.0.0

- Rebuilt from the original active FleetOne Security source while excluding every basename beginning with `0`.
- Preserved original models/extensions, fields, methods, XML IDs, and ACL IDs.
- Migrated Odoo 19 user-group handling from legacy `groups_id`/transitive compatibility code to `group_ids` and `all_implied_ids`.
- Replaced both legacy `_sql_constraints` declarations with `models.Constraint`.
- Added FleetWise-style company/department/location role scope metadata without creating later-addon dependencies.
- Hardened role assignment against Odoo Settings privilege escalation.
- Added explicit Auditor / Security Manager / Security Administrator role hierarchy without implying `base.group_system`.
- Added company-aware record rules and portal/public defense-in-depth rules.
- Made FleetOne security audit evidence backend-immutable.
- Completed professional list/form/search UI for roles, role matrix, access reviews, review lines, and audit logs.
- Added real Access Review workflow/statusbar, semantic action buttons, smart buttons, and One2many row actions.
- Extended standard Odoo user/company/partner/vehicle views for preserved original security metadata.
- Added compatibility aliases for historical FleetOne Security category XML IDs to canonical Base categories.
- Added source validator, enterprise evidence matrices, and meaningful Odoo tests.

