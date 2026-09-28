# FleetOne Compliance — Feature Preservation Matrix

| Baseline / predecessor intent | Decision | Corrected implementation |
|---|---|---|
| Compliance #34 in the published 40-addon order | KEEP_AND_IMPLEMENT | Cross-domain governance owner after Insurance #33; no #35+ dependency. |
| Tracker `_prepare_compliance_bridge_payload()` | KEEP EXACT | Same method and exact 7-key payload retained. |
| Historical Compliance ACL XML ID | KEEP | Repointed to the real Compliance Task Officer ACL. |
| Category / Requirement / Checklist masters | KEEP_AND_HARDEN | Focused company-aware models with reference protection. |
| Compliance Task lifecycle | KEEP_AND_HARDEN | Draft → Pending Evidence → In Review → Compliant/Non-Compliant/Waived → Closed, with governed Reopen. |
| Audit header + audit-line intent | KEEP_AND_HARDEN | Controlled Audit lifecycle; requirement Checklist Items expand into individual evidence lines. |
| Compliance Violation concept | KEEP_AND_CLARIFY | Model identity retained as `fleetone.compliance.violation`, UX label is **Compliance Finding** to avoid confusion with predecessor Traffic Violation ownership. |
| Incident intent | KEEP_AND_HARDEN | Unit/Driver/Assignment/Trip/Repair provenance plus controlled lifecycle. |
| Policy/SOP intent | KEEP_AND_HARDEN | Version, approve, activate, supersede, retire, new-version flow. |
| Compliance Certification intent | KEEP_AND_HARDEN | Audit-backed certificate lifecycle; does not duplicate License/Permit owner tables. |
| Vehicle compliance summary | KEEP_AND_HARDEN | Task/issue/score/status navigation on canonical `fleet.vehicle`. |
| HR Employee compliance extension | KEEP_AND_COMPLETE | Employee-target Tasks, Findings, Audits/Certificates and smart navigation implemented. |
| Settings | KEEP_AND_HARDEN | Compliance-owned due/audit defaults are consumed by planning wizards; auto-evaluate controls the due-task scheduler. |
| Assign Requirements wizard | KEEP_AND_HARDEN | Exact target scope and semantic duplicate prevention. |
| Schedule Audit wizard | KEEP_AND_HARDEN | Backend scope validation + shared checklist expansion helper. |
| Bulk status wizard | KEEP_AND_HARDEN | Dispatches only named governed model actions. |
| Import template wizard | KEEP_WITH_BOUNDARY | Deterministic CSV loader; no formula/macro/Python/domain execution. |
| Vehicle License / Permit lifecycle | REUSE OWNER | Read source signals from `fleetone_license`; no duplicate license model. |
| Driver license/certification lifecycle | REUSE OWNER | Read aggregate status from `fleetone_license_cert`. |
| Documents | REUSE OWNER | Read compliance/expiry counts from `fleetone_documents`. |
| PM / Repair / Recall | REUSE OWNER | Read owner summaries; Compliance records governance review only. |
| Traffic violations | REUSE OWNER | Read open violation count; Compliance Finding is a different governance concept. |
| Contract / Insurance | REUSE OWNER | Read active/effective source records; no duplicate contracts/policies. |
| General reminder/notification engine | DEFER_WITH_CONTRACT | `fleetone_alerts` #35 remains owner; #34 only owns its internal review activities/cron. |
| Tutorial controller/templates/demo | REJECT_WITH_REASON | Not active business capability; no public fake route ships. |
| Digit-prefixed backup files | REJECT | Excluded and validator-enforced. |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint` only. |

