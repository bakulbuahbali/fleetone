## 19.0.2.3.0 — 13 Oktober 2026

PM completion dari identitas RO yang sama dipakai ulang; nilai meter berbeda ditolak sebagai koreksi terpisah. Konversi distance saat handoff mengikuti UOM meter PM.

Static-only release verification; Odoo registry, upgrade, migrations and Windows workflows require runtime UAT.

# Changelog

## 19.0.2.1.2 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.1.1
- Runtime-proven Odoo 19 XML loader correction for `fleetone_pm`.
- Removed BOM/blank prefixes before XML declarations across every active PM XML file, including `security/pm_security.xml`.
- Normalized CSV prefixes so ACL headers are the first logical row.
- Re-audited Python AST, XML parseability, CSV/ACL structure, manifest assets, dependency direction, Odoo 19 `<list>` compatibility, and core PM business contracts as one bounded runtime family.
- Preserved FleetWise PM Group, PM Group Schedule, Unit PM Schedule template propagation, EACH/AT, FLOATING/REGULAR, service-level hierarchy, and Days/Miles/Hours/Fuel/Other Meter semantics.
- Windows Odoo runtime upgrade remains pending until this exact package upgrades successfully.


# Changelog

## 19.0.2.1.0
- Added real Assembly Code linkage to PM Repair Code while preserving Component Category separately.


# Changelog

## 19.0.2.0.3 — Odoo 19 inherited-view selector repair

- Repaired the third Windows activation failure reported on 2026-08-20 in `views/meter_replacement_views.xml`.
- Root cause: the inherited view selected a predecessor group by the translatable label `string="Preservation Options"`. Odoo 19 rejects `string` as a view-inheritance selector.
- Replaced the label-based selector with the stable technical anchor `//group[field[@name='carry_pm_schedules_requested']]`.
- Audited all seven inherited PM views and every inheritance XPath in the addon; no remaining `@string` selector exists.
- Added an Odoo regression test and deterministic `ODOO19_INHERIT_SELECTOR_STABILITY_GATE`.
- Repair cycles 1 and 2 remain preserved; no model, field, method, XML ID, ACL, record rule, PM workflow, FleetWise behavior, or predecessor ownership contract was removed.
- Codex was not used. This is bounded runtime repair cycle 3, the final repair cycle allowed by Hard Gate 14 for this install gate.
- If the next Windows retry still fails, no cycle 4 is allowed; return to architecture/root-cause review before any further source change.

## 19.0.2.0.2 — Odoo 19 date-filter default-period repair

- Repaired the second Windows activation failure reported on 2026-08-20 in `views/pm_completion_views.xml`.
- Root cause: the PM History date filter used `default_period="this_month"`; Odoo 19 only accepts documented period IDs such as `month`, `month-1`, `year`, quarter IDs, or custom filter IDs.
- Changed only the period identifier to `default_period="month"`; the visible filter name/label `this_month` / `This Month` remains stable.
- Audited every PM XML file: this was the only `default_period` occurrence in the addon.
- Added an Odoo regression test and deterministic `ODOO19_DATE_FILTER_DEFAULT_PERIOD_GATE` covering the whole shipped XML view set.
- Repair cycle 1 remains preserved; no model, field, method, XML ID, ACL, record rule, PM workflow, FleetWise behavior, or predecessor contract was removed.
- Codex was not used. This is bounded runtime repair cycle 2 from the supplied traceback.

## 19.0.2.0.1 — Windows install view-domain repair

- Repaired the Odoo 19 install failure reported on 2026-08-20 in `views/pm_group_line_views.xml`.
- Root cause: `fleetone.pm.group.line.pm_group_id` used `company_ids` in a relational-field domain. Odoo 19 view validation treated it as a model-field dependency, but `company_ids` is not a field on `fleetone.pm.group.line`.
- Removed company-context dependencies from PM relational selector domains that can be rendered while `company_id` is hidden by `base.group_multi_company`.
- Preserved multi-company security through existing record rules and backend company/scope constraints; no security boundary was moved into the UI.
- Added a regression test and deterministic `ODOO19_VIEW_DOMAIN_CONTEXT_GATE`.
- No PM feature, model, field, method, XML ID, ACL, record rule, workflow, FleetWise contract, or predecessor ownership was removed.
- Codex was not used. This is bounded runtime repair cycle 1 from the supplied traceback.

## 19.0.2.0.0 — Direct Full Addon Build

- Rebuilt `fleetone_pm` as authoritative FleetOne addon #20 PM scheduling engine.
- Excluded all digit-prefixed backup basenames from the implementation baseline.
- Removed tutorial controller/model/view/template/demo scaffold from production.
- Preserved the exact active eight-key `_prepare_pm_bridge_payload()` Tracker contract.
- Preserved and hardened legacy ACL XML ID `access_fleetone_pm_fleetone_pm`.
- Recreated Vehicle-era `fleetone.vehicle.pm.schedule` under its named owner.
- Extended Base `fleetone.pm.group` rather than creating a duplicate PM Group master.
- Added PM Repair Code, PM Group Schedule lines, live Due PM, Service Level packaging and immutable PM service evidence.
- Added a dedicated one-time Last Service Baseline wizard so existing Units can establish historical service correctly after Create/Update PM Schedule.
- Added identity locking for referenced PM Repair Codes/template lines.
- Added controlled system-owned Unit auto-generation that does not require the Unit creator to hold a PM role and does not assign root as PM Owner.
- Integrated Meter lifetime continuity and posted Fuel cumulative evidence.
- Added Create/Update, Complete PM, Last Service Baseline and Service Package wizards; statusbar, smart/body/row buttons; Search/List/Kanban/Pivot/Graph; PDF reports.
- Added 50 prepared Odoo tests and deterministic source validation.
- Replaced legacy `_sql_constraints` style with Odoo 19 `models.Constraint` only.
- No Core247 dependency and no executable dependency on FleetOne addon #21 or later.
