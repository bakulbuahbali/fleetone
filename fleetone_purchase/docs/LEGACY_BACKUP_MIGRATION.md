
# FleetOne Purchase — Legacy / Backup Treatment

The source baseline contained 14 `fleetone_purchase` file blocks. Two are backups because their **basename starts with `0`** and are excluded from the corrected addon:

- `00__manifest__.py`
- `models/00__init__.py`

The remaining 12 active files were inventoried. Their executable code was largely Odoo tutorial scaffolding/comments rather than a purchasing engine. The corrected addon therefore implements the business intent from the active folder structure, FleetOne predecessor contracts and FleetWise V6 without copying backup files into production.

No legacy `_sql_constraints` declaration exists in the corrected source; all FleetOne-owned database invariants use Odoo 19 `models.Constraint` and Python business validation where appropriate.

