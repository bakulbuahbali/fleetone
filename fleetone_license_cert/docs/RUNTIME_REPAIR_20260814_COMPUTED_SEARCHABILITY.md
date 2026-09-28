# FleetOne License & Certification — Runtime Repair 2026-08-14

## Trigger

Odoo 19 rejected `views/fleetone_driver_views.xml` while installing `fleetone_license_cert`.

Runtime message:

`Unsearchable field “license_cert_compliance_status” ... in domain of filter_license_non_compliant`

## Root cause

`fleetone.driver.license_cert_compliance_status` was a non-stored computed Selection field and the search view used it in filter domains. The field had neither `store=True` nor an explicit `search=` method, so the Odoo ORM could not translate the filter into a database search domain.

## Bounded correction

The field remains non-stored because the aggregate status is time-sensitive and depends on live license/certification/medical/training expiry evidence.

The field now declares:

`search="_search_license_cert_compliance_status"`

The downstream boolean `license_cert_operationally_compliant` also receives an explicit search method so later Assignment/Trip domains can safely use the canonical compliance signal.

Search logic reproduces the same four aggregate states:

- `no_record`
- `compliant`
- `warning`
- `non_compliant`

using the underlying stored compliance/expiry evidence.

## Prevention

`scripts/validate_manifest.py` now includes a computed-field searchability gate. A future XML search domain referencing a computed Driver field without `store=True` or `search=` will fail source-static validation.

## Scope

This is a bounded Odoo 19 runtime compatibility repair. No model ownership, feature, field, method, ACL, workflow, or dependency contract was removed.

Runtime after this repair remains pending until the corrected addon installs successfully on the user's Windows Odoo 19 instance.

