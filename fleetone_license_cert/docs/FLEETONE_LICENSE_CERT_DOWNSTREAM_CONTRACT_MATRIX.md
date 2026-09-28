# FleetOne License & Certification — Downstream Contract Matrix

| Later addon | Contract exposed by #8 | Rule |
|---|---|---|
| `fleetone_license` #9 | Complete `fleetone.license.type` master; named-owner handoff for `fleetone.vehicle.license`, `fleetone.permit`, `fleet.vehicle` licensing bridge | #9 depends forward on #8 and reuses the License Type master. Old `fleetone.employee.license` must be reconciled/migrated to #8, not run in parallel. |
| `fleetone_documents` #10 | Driver License/Certification attachments + `fleetone.driver.medical.documents_document_id` handoff | #8 never imports a #10 model. #10 may extend the bridge later. |
| `fleetone_assignment` #26 | `fleetone.driver.license_cert_operationally_compliant` and compliance status | Assignment may consume the signal but #8 does not own assignment history. |
| `fleetone_trip` #27 | Driver compliance status/navigation | Trip may validate eligibility through public fields/actions without modifying evidence. |
| `fleetone_payroll_time` #28 | `fleetone.driver.training.time_id`, `_time_tracker_model_loaded`, `_prepare_time_tracker_vals`, `_sync_time_tracker_create_or_update` | Dynamic bridge activates only after #28 is loaded. |
| `fleetone_compliance` #34 | Driver-level and record-level compliance/expiry states | Compliance aggregates; it does not replace source evidence. |
| `fleetone_alerts` #35 | expiry dates/statuses and cron-safe review hooks | Alerts may extend notification delivery; #8 keeps source-of-truth dates. |
| Reporting/Dashboard/AI | stable model identities and status fields | Read/aggregate only unless a named extension contract says otherwise. |

