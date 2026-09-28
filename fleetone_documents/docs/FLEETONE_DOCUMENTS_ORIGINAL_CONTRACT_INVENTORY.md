# FleetOne Documents — Original Active Contract Inventory

Authoritative baseline: latest user-supplied FleetOne export. Every file whose **basename begins with digit `0` is excluded**.

Baseline measurements captured in `scripts/original_active_contract.json`:

- active files: **24**
- original model/extension identities: **10**
- original active `models.Constraint`: **7**
- original active legacy `_sql_constraints`: **0**
- original active ACL XML ID: `access_fleetone_documents_fleetone_documents` (the baseline CSV itself targeted a nonexistent scaffold model and used `base.group_user`; the ID is preserved but its target/security defect is corrected)

Original identities:

1. `fleetone.document.mixin`
2. `fleetone.document.type`
3. `fleetone.document.tag`
4. `fleetone.document`
5. `fleetone.document.line`
6. `fleet.vehicle`
7. `hr.employee`
8. `stock.picking`
9. `mail.activity`
10. `res.company`

The exact baseline file hashes, fields and methods are stored in the JSON snapshot and checked by `scripts/validate_manifest.py`.

