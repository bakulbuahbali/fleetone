
# FleetOne Vendor — Correction Ledger

## Preservation-first
- Excluded every backup file whose basename starts with `0`.
- Preserved all original active model, field, method, XML-ID and ACL-ID contracts.
- Kept `res.partner` as Vendor identity/contact authority.
- Kept all original FleetWise commercial references, contracts, ratings,
  coverage, history, sequences, crons and generic integration hooks.
- Consolidated only the duplicate Python declaration of the same ZIP model; no
  logical model/field/method was removed.

## Odoo 19
- Replaced every legacy `_sql_constraints` declaration with `models.Constraint`.
- Standardized list-view/action syntax on `list`.
- Repaired the empty original `wizard_views.xml`.
- Changed sequence initial-value XML to `number_next`.
- Added direct `mail` and `account` dependencies because the source directly
  uses mail mixins and accounting bridge models.

## Business/data correctness
- Vendor/Price/Terms/Tax codes normalize to stable uppercase values.
- Corrected Net 7/14/30/45/60 seed due days and 1/10 / 2/10 Net 30 discount data.
- Vendor Tax onchange now reads Base Tax `tax_rate`, not the nonexistent `rate`.
- Price Level's two original markup field names are synchronized to avoid drift.
- Added company-coherence validations across Vendor-domain relations.
- Original crons now call real, bounded model methods.

## Enterprise usability
- Added real Vendor compliance workflow and smart-button dashboard.
- Expanded Contract and Service Rating workflows.
- Added FleetWise-style ZIP/postal locator with One2many Open Vendor action.
- Completed professional list/search/form coverage.

## Security
- Removed generic internal-user full CRUD from Vendor-domain ACLs.
- Added FleetOne Viewer/User/Manager rights and company record rules.
- Protected workflow transitions, confirmed history and integration write helpers.
- Removed unrestricted `sudo()` from PO/Receipt and Contract attachment counts.

No Core247 code or dependency is present.

## Odoo 19 display-name search hardening

- Added Odoo 19 `_search_display_name` Vendor lookup and retained `_name_search` as a compatibility wrapper for older FleetOne callers.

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


