# FleetOne Base — Change Log / Correction Ledger

## Preservation-first corrections

- Excluded all basename-`0*` backup files from the corrected addon.
- Retained all original active model, field and method contracts detected by AST inventory.
- Retained all parsable original active XML IDs and original ACL CSV IDs.
- Repaired malformed/empty active XML instead of deleting the files.
- Preserved unmanifested active `99_fleetone_mail_templates.xml` as a valid non-loaded reference because the explicit backup rule only excludes basenames beginning with `0`.

## Odoo 19 corrections

- Replaced the two original legacy SQL-constraint declarations with `models.Constraint` and added justified Odoo 19 database invariants for Unit ID and Highway Tax monthly rates.
- Adapted master `display_name` and `name_search` to Odoo 19 while retaining a compatibility `name_get` helper.
- Replaced obsolete view-mode syntax with `list` and corrected search-group structure.
- Converted loaded mail-template expressions from legacy `${...}` style to current template expressions.
- Separated demo records from production `data` load.

## Enterprise functional hardening

- Added real Highway Tax July-to-June monthly proration and UI actions required by FleetWise V6.
- Hardened Unit ID normalization/uniqueness/length and basic lifecycle/physical-value consistency.
- Reworked Base security to explicit roles and multi-company rules.
- Replaced direct master deletion with a manager-only reference-preserving workflow.
- Hardened Global Wizard method execution with an explicit target-model allowlist.
- Made FleetOne audit logs backend-immutable.
- Completed Base master, Unit, partner, company, and settings UI coverage.

No Core247 code or dependency is part of this corrected addon.
