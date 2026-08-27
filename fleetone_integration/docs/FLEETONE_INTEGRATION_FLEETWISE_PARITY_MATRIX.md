# FleetOne Integration — FleetWise Version 6 Parity

FleetWise Version 6 includes a Fuel Pump Interface that imports external fuel transactions
into fuel ticket work and uses Pump Code/Tank configuration. FleetOne #38 modernizes that
transport concern into a secured webhook/API layer while keeping Fuel #15 as the Ticket,
Pump and Tank owner. FleetWise also depends on operational history/reporting data that
FleetOne now exposes through fixed owner-safe outbound adapters.

| Functional direction | FleetOne Integration adaptation | Status |
|---|---|---|
| External Fuel Pump transactions | Authenticated adapter resolves active Fuel Pump/Tank and creates Draft Pump Import Fuel Ticket | OWNER-SAFE |
| Pump ↔ Tank identity | Uses Fuel-owned Pump/Tank masters, never duplicates them | OWNER-SAFE |
| External GPS/IoT | Device pairing + immutable Telemetry Messages | ENTERPRISE EXTENSION |
| Meter data | Meter public owner service `create_reading_from_source(..., source='api')` | OWNER-SAFE |
| External ERP/EDI | Fixed PO/Receipt acknowledgements + outbound publication | ENTERPRISE EXTENSION |
| Cross-module data export | Fixed allow-listed outbound adapters through #37 | ENTERPRISE EXTENSION |
| Auditability | Event/Attempt/Sync Run immutable evidence | ENTERPRISE HARDENING |
| Retry/failure control | bounded retries + dead-letter workflow | ENTERPRISE HARDENING |
| Authentication | API Key/HMAC + clock skew + rate/body limits | ENTERPRISE HARDENING |
| Later mobile/AI | stable secured backend/evidence contracts | DEFERRED WITH CONTRACT |
