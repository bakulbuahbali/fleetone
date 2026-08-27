# FleetOne Integration — Full Structural Inventory

## Original active baseline

After excluding digit-prefixed backup basenames, the supplied active Integration #38 folder
contains 14 files. Most are commented Odoo tutorial scaffold. The executable FleetOne
business contracts are the Tracker Unit external payload bridge, Tracker Rate external
sync fields/payload bridge, and the historical ACL external ID.

## Final persistent owner models

1. `fleetone.integration.provider` — external-system registry.
2. `fleetone.integration.channel` — governed inbound/outbound transport endpoint.
3. `fleetone.integration.mapping` — fixed adapter mapping header.
4. `fleetone.integration.mapping.line` — fixed field mapping line.
5. `fleetone.integration.event` — governed inbound/outbound event queue/evidence.
6. `fleetone.integration.attempt` — immutable transport-attempt evidence.
7. `fleetone.integration.telemetry.device` — external GPS/IoT identity pairing.
8. `fleetone.integration.telemetry.message` — immutable normalized telemetry evidence.
9. `fleetone.integration.sync.profile` — outbound source/channel schedule policy.
10. `fleetone.integration.sync.run` — immutable synchronization-run evidence.

## Transient models

- `fleetone.integration.test.connection.wizard`
- `fleetone.integration.manual.payload.wizard`
- `fleetone.integration.retry.events.wizard`
- `fleetone.integration.push.source.wizard`

## Predecessor / standard extensions

- `fleetone.tracker.unit` — exact 10-key payload + Integration navigation/publish.
- `fleetone.tracker.rate` — exact original external fields/payload + sync evidence.
- `fleet.vehicle` — external Unit identity + Integration/Telemetry navigation.
- `fleetone.vendor` — consumes Vendor-published `_integration_sync_record()` hook.
- `purchase.order` — protected Integration EDI metadata + publish/navigation.
- `stock.picking` — protected Integration EDI metadata + publish/navigation.
- `fleetone.alert.event` — publish/navigation only; Alerts remains owner.
- `fleetone.reporting.run` — completed evidence publication only.
- `fleetone.dashboard.workspace` — active aggregate publication only.
- `res.config.settings` — queue, payload-size and development HTTP controls.

## Runtime assets

Five Integration roles; ACLs/company rules; Event/Sync sequences; queue/profile crons;
10 Search/List/Form view sets; analytical Event/Telemetry/Sync views; four modal wizards;
predecessor smart buttons; Settings; menu hierarchy; two QWeb evidence reports; fixed
adapter/auth/payload/HTTP services; public authenticated webhook controller; documentation,
validators and prepared tests.


## Final packaged source inventory

Final source inventory at packaging: **93 files**, including **47 Python**, **23 XML** and
**1 CSV** file; **10 owned persistent models**, **4 transient models**, **10 predecessor/standard
extensions**, **44 fixed outbound adapters**, **6 fixed inbound adapters**, **107 XML IDs**, and
**72 prepared Odoo test methods**. Deterministic validation evidence is recorded in
`SOURCE_STATIC_VALIDATION.txt`, `PREDECESSOR_STATIC_VALIDATION.txt`, and
`NEGATIVE_GUARDRAIL_VALIDATION.txt`.
