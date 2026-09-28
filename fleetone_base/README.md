# FleetOne Base — Odoo 19 Community

`fleetone_base` is the standalone enterprise foundation for FleetOne. It preserves the active original FleetOne Base contract, hardens it for Odoo 19, and provides the shared master-data, Unit Master extensions, security, configuration, audit, sequence, and utility contracts used by later FleetOne addons.

## Baseline and scope

- Authoritative implementation baseline: original active `fleetone_base` source.
- Backup rule: any file whose **basename starts with `0` is excluded** from the corrected addon.
- Functional blueprint: FleetWise Documentation Version 6.
- Platform: Odoo 19 Community.
- Architecture: FleetOne standalone; no Core247 dependency or bridge is required.
- Preservation rule: active original model/field/method/XML-ID/ACL contracts are preserved unless a documented Odoo 19 hardening change is required.

## Implemented foundation

The addon owns ten FleetOne master tables: Class Code, Cost Code, Department, Highway Tax Code, Location, PM Group, Price Level, Tax Code, Terms Code, and Unit Status. It also extends `fleet.vehicle` as the FleetOne Unit Master, `res.partner` for FleetOne commercial roles/defaults, `res.company` and `res.config.settings` for System Control, and provides reusable company/master-code/date-range/PDF/sequence/stage/audit/mail helpers.

FleetWise Highway Tax monthly proration is implemented with a real **Create Monthly Rates** action, a Monthly Rates smart button, and a protected One2many schedule. Base-owned Unit Master fields are exposed by extending the standard Odoo Fleet form/list/search rather than creating a second vehicle master.

## Odoo 19 hardening

- Legacy SQL constraint declarations were replaced with `models.Constraint`.
- Master codes normalize to uppercase and are unique per company/shared scope.
- Unit ID normalizes to uppercase, is limited to 12 characters, and is unique per company.
- Master direct delete is denied to normal managers; the controlled **Replace & Delete** workflow moves Many2one references atomically first.
- Global Wizard operations require FleetOne Manager backend authorization and arbitrary model-method execution is not allowed unless the target model explicitly allowlists the method.
- Audit log records are backend-immutable.
- Odoo 19 `<list>` and current search-view structure are used.
- Production data and demo data are separated in the manifest.

## Enterprise UI

All ten browsable Base masters have professional form/list/search views and actions. Search views include code/name plus useful business filters and groupings. `fleet.vehicle` uses Odoo's real Fleet workflow statusbar; no decorative duplicate statusbar is introduced.

## Security roles

Viewer and User receive read-only access to Base master configuration. Manager can create/update Base masters but cannot directly unlink them. Audit Manager can read immutable audit logs. Administrator inherits Manager and Odoo Settings administration. Multi-company rules allow records belonging to allowed companies plus shared (`company_id=False`) master records.

See `SECURITY.md` and `docs/FLEETONE_BASE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md`.

## Validation status

Source/static validation is included in `scripts/validate_manifest.py`. The test suite is prepared for Odoo runtime execution, but this packaged source has **not** been installed or executed in the user's Windows Odoo database by ChatGPT. Runtime acceptance must therefore be performed separately.


## Home Menu Navigation Contract

FleetOne is intentionally presented as nine top-level enterprise applications in the Odoo Home Menu. There is no visible single `FleetOne` wrapper application. The nine top-level domains are:

1. FleetOne Master
2. Repair & Maintenance
3. Tire & Fluid
4. Fleet Operations
5. Cost & Expense
6. Compliance & Insurance
7. Tools & Inventory
8. Fleet Analytics
9. Administration & Integration

`fleetone_base` owns the runtime reconciliation point. Upgrading `fleetone_base` once reconciles existing FleetOne menu records across installed addons by their `ir.model.data` module ownership, so individual addon upgrades are not required merely to expose the corrected Home Menu structure.
