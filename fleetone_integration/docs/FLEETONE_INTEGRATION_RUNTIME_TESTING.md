# FleetOne Integration — Runtime Acceptance

Source/static PASS is not runtime acceptance. Required Odoo 19 CE runtime checks:

1. fresh install and upgrade against a real FleetOne database;
2. confirm `fleetone.integration.channel.search` compiles and the **Failed Events** filter
   returns Channels having `failed` or `dead_letter` Integration Events; then open all ten
   Search/List/Form view sets and inherited predecessor views;
3. role matrix and cross-company isolation;
4. API Key and HMAC webhook calls including bad signature, timestamp skew, duplicate event,
   payload limit and rate limit;
5. GPS Device pairing and immutable Telemetry Message creation without Tracker transfer mutation;
6. Meter ingestion through `create_reading_from_source(..., source='api')`;
7. Fuel Pump payload resolves active Pump/Tank and creates Draft Fuel Ticket; verify no auto-post;
8. PO/Receipt acknowledgement modifies only protected Integration metadata;
9. outbound HTTPS exact-host success, 3xx redirect rejection and retry/dead-letter behavior;
10. all fixed source adapters/profile scheduling and Run As User owner permissions;
11. QWeb Event/Sync Run rendering; scheduler/idempotency; one upgrade/idempotency cycle;
12. execute every prepared `fleetone_integration` test.

If runtime fails, use the earliest exact traceback. Codex, if used, gets no more than two
bounded correction cycles per proven root-cause family. Do not redesign architecture or
patch predecessors/Odoo core without direct evidence.
