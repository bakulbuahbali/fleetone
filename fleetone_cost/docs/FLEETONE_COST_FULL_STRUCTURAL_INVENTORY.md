# FleetOne Cost — Full Structural Inventory

## Authoritative active baseline

Files whose basename starts with `0` were excluded before inventory.

- Active source files: **31**
- Models/extensions: **6**
- Direct field declarations: **68**
- Methods: **40**
- XML IDs: **56**
- ACL IDs: **10**
- Legacy `_sql_constraints` classes: **3**

Original model identities/extensions:
- `fleet.vehicle.log.contract`
- `fleet.vehicle.log.services`
- `fleetone.cost.analytics`
- `fleetone.cost.code`
- `fleetone.cost.dimension`
- `fleetone.cost.tag`

## Corrected source inventory

- Models/extensions discovered: **9**
- Direct field declarations discovered: **75**
- Methods discovered: **66**
- XML IDs discovered: **78**
- ACL IDs discovered: **13**

## Preservation comparison

- Missing original model identities: **0**
- Missing original methods: **0**
- Missing original XML IDs: **0**
- Missing original ACL IDs: **0**
- Unexplained missing original fields: **0**

The following **direct declarations** were intentionally not duplicated because
their runtime/API field is already owned by the canonical predecessor or Odoo 19
model:
- `fleet.vehicle.log.contract.company_id` — Native Odoo 19 field on fleet.vehicle.log.contract.
- `fleet.vehicle.log.contract.currency_id` — Native Odoo 19 field on fleet.vehicle.log.contract.
- `fleet.vehicle.log.services.company_id` — Native Odoo 19 field on fleet.vehicle.log.services.
- `fleet.vehicle.log.services.currency_id` — Native Odoo 19 field on fleet.vehicle.log.services.
- `fleetone.cost.code.active` — Inherited from Base-owned fleetone.master.code.mixin.
- `fleetone.cost.code.analytic_account_id` — Inherited from Base-owned fleetone.cost.code.
- `fleetone.cost.code.code` — Inherited from Base-owned fleetone.master.code.mixin.
- `fleetone.cost.code.color` — Inherited from Base-owned fleetone.cost.code.
- `fleetone.cost.code.company_id` — Inherited from Base company mixin.
- `fleetone.cost.code.description` — Inherited from Base-owned fleetone.master.code.mixin.
- `fleetone.cost.code.display_name` — Inherited/computed by Base-owned Cost Code contract.
- `fleetone.cost.code.name` — Inherited from Base-owned fleetone.master.code.mixin.
- `fleetone.cost.code.sequence` — Inherited from Base-owned fleetone.master.code.mixin.

This is an ownership correction, not feature deletion. The field names remain
available on the combined Odoo model after dependencies load.

## Odoo 19 constraints

The three legacy `_sql_constraints` declarations in the active baseline are
replaced/canonicalized as follows:

- Cost Code uniqueness: owned by the Base `fleetone.cost.code` Odoo 19
  `models.Constraint` plus the Cost compatibility backstop.
- Cost Dimension uniqueness: `models.Constraint` plus a Python shared-company
  NULL-semantics backstop.
- Cost Analytics uniqueness: `models.Constraint` plus a Python nullable
  dimension backstop.

LEGACY_SQL_CONSTRAINTS_REMAINING: 0
ORIGINAL_ACTIVE_FEATURE_LOSS: NONE

