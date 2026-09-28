# FleetOne Documents — Downstream Contract Matrix

| Later addon | Contract #10 provides | Ownership boundary |
|---|---|---|
| `fleetone_repair` #22 | central document/file engine and future target extension point | Repair owns RO lifecycle; #10 does not depend on it. |
| `fleetone_contract` #32 | `document_scope='contract'`, type/tag/file/version engine | Contract owns contract master/lifecycle. |
| `fleetone_insurance` #33 | `document_scope='insurance'`, evidence engine | Insurance owns policy/claim engine. |
| `fleetone_compliance` #34 | compliance/expiry evidence and stable document links | Compliance consumes evidence; it does not replace #10. |
| `fleetone_alerts` #35 | stable expiry/compliance fields and native activities | Alerts may consume status; #10 has no reverse dependency. |
| `fleetone_reporting` #36 | searchable/stored expiry/compliance/target fields | Reporting is read/aggregate only. |
| `fleetone_integration` #38 | stable document identifiers and attachment/version contracts | Integration owns external transport/API. |
| `fleetone_mobile` #39 | document read/action contracts subject to security | Mobile does not bypass backend permissions. |
| `fleetone_ai_predictive` #40 | document/compliance signals if useful | AI consumes evidence only. |

No later addon appears in the #10 manifest.

