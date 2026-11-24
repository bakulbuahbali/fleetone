# FleetOne QueryOne Presentation

New companion addon, version 19.0.1.0.1, Odoo 19 CE. Install beside existing QueryOne, AlertOne and FleetOne AlertOne Bridge.

Read `docs/PANDUAN_PRESENTASI_ID.md` before execution. Eight Registered Handler recipes create real source records and call owner actions. Fifty catalogue conditions have recipes. Six read-only SQL queries inspect outcomes. Existing business modules are not replaced.

The source is statically checked; 25 standalone ownership/preflight tests passed. Odoo runtime and 40 UAT cases remain NOT RUN. This is a development release candidate, not a runtime-verified deployment.

No business sudo, no editable Python, no direct alert INSERT, no forced computed state, no automatic policy/role changes, and no reset of immutable inspection or ledger evidence.

Fixtures use the non-addon namespace `__fleetone_present__` so removing this companion addon does not enqueue audit/business evidence for module-data deletion. Reinstall can reuse the ownership identities. Query definitions themselves use the normal addon namespace.
