
# FleetOne Tickler — Downstream API Contract

Later corrective-work ownership consumes Tickler, never the reverse.

- `record._prepare_repair_bridge_payload()` returns Tickler, Unit, Repair Code, Category, severity, priority, due date and finding text.
- `fleetone.vehicle.tickler.get_repair_candidates(vehicle_id, include_warning=True)` returns candidate payloads for one Unit.
- `record.resolve_from_owner(values, token)` is an in-process capability path reserved for the later owner. The token is a Python object identity and cannot be forged through JSON/RPC.

No field in this addon points to a later Repair Order/Recall/Workshop model. Source references are generic provenance only and are validated against installed models when used.



