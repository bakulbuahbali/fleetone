# FleetOne License — Downstream Contract Matrix

| Later addon | Contract exposed by #9 |
|---|---|
| `fleetone_documents` #10 | Link/classify richer digital documents against `fleetone.unit.license`, `fleetone.vehicle.license` or `fleetone.permit`; existing `ir.attachment` evidence remains valid. |
| `fleetone_tracker` #11 | No ownership; may consume Unit compliance but never alter regulatory history. |
| `fleetone_assignment` #26 / `fleetone_trip` #27 | May gate operational dispatch using Unit document compliance; no reverse dependency here. |
| `fleetone_compliance` #34 | Cross-domain compliance can consume `fleetone_license_cert_status`, child `compliance_status`, expiry and mandatory-type rules. |
| `fleetone_alerts` #35 | May aggregate/escalate expiry events; #9 keeps local review activities only. |
| reporting/dashboard/AI | Read canonical Unit-document and regulatory status records; do not create shadow license masters. |

Dependencies stay one-directional. #9 does not import later addons.

