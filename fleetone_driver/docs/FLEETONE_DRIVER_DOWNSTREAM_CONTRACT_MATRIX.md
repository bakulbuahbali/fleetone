

# FleetOne Driver — Downstream Contract Matrix

| Named downstream addon | Order | Driver contract it may consume | Ownership rule |
|---|---:|---|---|
| fleetone_license_cert | #8 | Driver identity + HR/Contact bridge | Own license/certification/medical/training reconciliation; never redefine Driver Master. |
| fleetone_documents | #10 | Driver identity/contact/employee IDs | Own document type/document records. |
| fleetone_repair | #22 | `is_mechanic`, `ro_billing_rate`, HR/Driver links | Use Driver/HR mechanic defaults; Repair owns labor transactions. |
| fleetone_assignment | #26 | Driver, Unit, partner/employee bridge; `_fleetone_create_assignment_history` hook | Own full Unit–Driver assignment history and conflict rules. |
| fleetone_payroll_time | #28 | Driver/employee identity and mechanic role | Own payroll/time-tracker records and productivity comparison inputs. |
| fleetone_violation | #29 | `fleetone.driver` identity | Own violation/violation-line history. |
| fleetone_alerts | #35 | Driver status/eligibility and later compliance owners | Own alert generation; Driver must not create alert engine. |
| fleetone_reporting | #36 | Stable Driver code/profile fields | Read/report only; no ownership reversal. |
| fleetone_ai_predictive | #40 | Stable Driver identity and operational status | Consume features only; no Driver ownership. |

Driver itself has no reverse hard dependency on any row above.



