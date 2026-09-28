# FleetOne Meter Architecture

## Core principle

The Meter subsystem separates **physical device truth** from **Unit lifetime usage**.

- `value` is the reading physically displayed/reported by the installed meter.
- `reading_offset` belongs to Meter Master and represents continuity across replacement.
- `effective_value = value + reading_offset` is the Unit-lifetime value used for downstream scheduling/analysis and native odometer synchronization.

When a replacement meter starts at a different physical value, the wizard computes:

`new_offset = old_lifetime_value - new_start_value`

so the opening `effective_value` of the new device equals the closing lifetime value of the old device.

## Evidence chain

Meter Reading lifecycle is `draft -> posted -> void`. Posted/void facts are protected from ordinary editing/deletion. Replacements are persistent immutable cutover evidence. A back-dated reading never silently rewrites later physical readings; recalculation re-evaluates dependent deltas/validation instead.

## Odoo Fleet coexistence

For odometer-type meters configured to synchronize, a Posted Meter Reading creates a linked native `fleet.vehicle.odometer` record using `effective_value`. Links are protected so direct deletion/editing cannot orphan Meter evidence.

## Tracker relationship

Tracker owns location/movement history. Tracker's meter value is movement evidence, not an independent authoritative Meter history. Meter validates that snapshot and may convert it into a draft/posted Meter Reading according to company policy.

## Documents relationship

FleetOne Documents owns document/attachment lifecycle. Meter adds references and a `meter` scope but does not recreate attachment/version engines.

## Bootstrap

Post-init provisioning creates a primary Meter Master only for FleetOne-managed Units lacking one. Existing Odoo odometer/hour/other summary is used as opening evidence where present. Bootstrap elevation is deliberately narrow and is not available as a client-spoofable context string.

