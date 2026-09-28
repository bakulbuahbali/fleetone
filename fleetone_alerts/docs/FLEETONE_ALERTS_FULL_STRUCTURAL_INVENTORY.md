# FleetOne Alerts — Full Structural Inventory

## Original active baseline

After excluding digit-prefixed backup basenames, the active original Alerts folder has
14 files. Most are commented Odoo tutorial scaffold. The meaningful executable business
contracts are the two Tracker extensions plus the historical ACL external ID. The
original active manifest is minimal (`base` + tutorial views) and does not implement the
business alert engine described by the addon summary.

## Final owned persistent models

1. `fleetone.alert.channel` — governed delivery-channel master.
2. `fleetone.alert.subscription` — user/rule/Unit/Driver subscription scope.
3. `fleetone.alert.rule` — fixed whitelisted source adapter + timing/delivery policy.
4. `fleetone.alert.event` — central alert identity and protected lifecycle.
5. `fleetone.alert.delivery` — immutable delivery evidence.
6. `fleetone.alert.execution` — immutable rule-run evidence.
7. `fleetone.alert.digest` — auditable daily/manual digest snapshot.

## Transient models

- `fleetone.alert.run.rules.wizard`
- `fleetone.alert.acknowledge.wizard`
- `fleetone.alert.resolve.wizard`
- `fleetone.alert.send.digest.wizard`

## Predecessor / standard extensions

- `fleetone.tracker.history` — exact original alert-candidate bridge + generated-alert action.
- `fleetone.tracker.unit` — exact original payload + Alert smart navigation.
- `fleet.vehicle` — Alert smart navigation.
- `fleetone.driver` — Alert smart navigation.
- `fleetone.compliance.task` — Alert smart navigation.
- `fleetone.compliance.certification` — Certificate-expiry Alert smart navigation.
- `fleetone.insurance.policy` — Alert smart navigation.
- `fleetone.contract` — Alert smart navigation.
- `fleetone.repair.order` — Alert smart navigation.
- `res.config.settings` — evaluation/digest/cooldown/batch controls.

## Operational assets

The package includes five Alerts security roles, ACLs and company rules; event/run/digest
sequences; activity type; in-app/activity/email channels; default seed rules; email
template; 22 fixed default source rules including Compliance Certificate expiry; hourly
rule evaluation and daily digest preparation; seven Search/List/Form
view sets; Alert Event Kanban/Calendar/Pivot/Graph; Execution Pivot/Graph; four modal
wizards; predecessor smart buttons; Settings; menu hierarchy; two QWeb reports; static
module description; validators; source documentation; and prepared Odoo tests.

Final source inventory at packaging: **81 files**, including **36 Python**, **24 XML**
and **1 CSV** file; **7 owned persistent models**, **4 transient models**, **10 predecessor/
standard extensions**, **22 fixed source adapters/default rules**, **113 XML IDs**, and
**72 prepared Odoo test methods**. Exact validation evidence is recorded in
`SOURCE_STATIC_VALIDATION.txt`.

