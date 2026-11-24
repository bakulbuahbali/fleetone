
# FleetOne Mobile — FleetWise Version 6 Parity

FleetWise Version 6 explicitly documents Pre Trip Inspection with Unit and Employee,
Odometer/Hour Meter input, Pass/Fail and comment. FleetOne preserves that business intent
through the completed Trip owner and exposes it to Mobile rather than creating a second
inspection model.

| FleetWise / FleetOne direction | Mobile #39 treatment | Status |
|---|---|---|
| Pre Trip Inspection | Create/post `fleetone.trip.inspection` and owner lines | OWNER-SAFE |
| Odometer / Hour Meter | Trip owner and Meter public service | OWNER-SAFE |
| Pass / Fail / Comment | Trip Inspection line result/comment | OWNER-SAFE |
| Unit / Employee context | Trusted Device links Unit/Driver/User | IMPLEMENTED |
| Field access | Trusted device + real-user authorization | ENTERPRISE EXTENSION |
| Offline field work | Idempotent offline queue | ENTERPRISE EXTENSION |
| Field evidence | Media checksum + GPS/heartbeat evidence | ENTERPRISE EXTENSION |
| Alerts in field | Mobile Inbox + role-authorized Alert triage | ENTERPRISE EXTENSION |

Mobile security, offline synchronization and token governance are modern enterprise
extensions; they are not claimed as pixel-for-pixel legacy FleetWise features.

