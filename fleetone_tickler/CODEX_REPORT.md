
# FleetOne Tickler — Runtime Owner-Delete Closure Report

## Identity

- Project: FleetOne standalone
- Addon: `fleetone_tickler` (#21)
- Target: Odoo 19 Community
- Functional blueprint: FleetWise Documentation Version 6
- Authoritative implementation baseline: latest user-supplied active FleetOne source, excluding digit-prefixed backup basenames
- Current package version: `19.0.2.0.3`
- Implementation mode: bounded predecessor-owner repair; no Demo private-token bypass

## Proven runtime defect family

FleetOne Demo Reset called the public Tickler parent `unlink()`. The Tickler owner correctly validates Draft/Cancelled state and exact history bounds, then explicitly removes its `fleetone.tickler.event` children with the private `_TICKLER_INTERNAL_TOKEN`. The child method accepted that capability, but Odoo ACL had no unlink-granting group for `fleetone.tickler.event`, so `super().unlink()` failed with `Access Error: No group currently allows this operation.`

The repair is deliberately owner-local: Manager receives a read+unlink ACL bridge on the immutable Event model. The Event's Python `unlink()` guard remains unchanged, so a Manager cannot directly delete evidence through RPC/UI. Only the Tickler owner's private capability path can reach the ACL-authorized `super().unlink()`.

## Cross-family audit result

The protected baseline-child family was reviewed end-to-end. Tool Event, Tool Assignment Event, Assignment History and Trip Event use database `ondelete="cascade"` while their parents call only `super().unlink()`, so their immutable child `unlink()` methods are intentionally not invoked. Purchase Order Line is likewise parent-cascade verified. Tickler is the unique family whose parent explicitly invokes child ORM `unlink()`, therefore it uniquely requires the narrow child ACL bridge.

## Evidence status

- Source/static validation: PASS after repair
- Negative guardrail mutations: PASS
- Python compileall: PASS
- Odoo tests: prepared, not executed in this container
- Windows Odoo upgrade/runtime Reset: NOT YET VALIDATED
- Codex: not executed

No runtime PASS is claimed until the user upgrades this owner addon and proves the Reset path in the target Odoo database.

