
# Changelog

## 19.0.2.0.0

- Rebuilt from original active FleetOne Vendor source; excluded all basenames
  starting with `0`.
- Preserved all 12 original model identities, 242 fields, 100 methods, 96 XML
  IDs, and 9 ACL IDs.
- Replaced every legacy `_sql_constraints` declaration with Odoo 19
  `models.Constraint`.
- Consolidated the duplicate ZIP Coverage model declaration without data/API
  loss.
- Attached and backend-hardened the original integration mixin.
- Added company-coherence guards and role-based ACL/rule architecture.
- Added advanced vendor compliance, contract, rating, and history governance.
- Added FleetWise-style partial ZIP vendor locator with One2many result action.
- Added Odoo accounting bridges for Terms and Vendor Tax references.
- Completed enterprise form/list/search coverage.
- Implemented original cron method contracts safely.
- Corrected seeded due-day and early-payment-discount semantics.
- Added deterministic source validator, 20 prepared Odoo tests, Enterprise
  Development Guardrail, and source-completion evidence.

## 19.0.2.0.1 — Odoo 19 Search View Runtime Correction

- Corrected the real Windows Odoo 19 install failure:
  `Invalid view fleetone.vendor.search definition`.
- Root cause was the legacy search wrapper
  `<group expand="0" string="Group By">`.
- The same wrapper existed in all eight independently browsed Vendor search
  views, so the root cause was corrected in one bounded pass.
- Only the invalid `expand` and `string` wrapper attributes were removed.
  Every search field, filter, domain, Group By filter, XML ID, action, model,
  ACL, workflow, and business feature is preserved.
- `scripts/validate_manifest.py` now rejects this Odoo 19 schema regression.
- Codex was not used for this runtime correction.


