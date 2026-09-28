

# Dataset Validation Report Design

Validation evidence uses PASS/WARN/FAIL/GAP, a unique validation token and stable
check codes. `Ready` is promoted only by the validation service.

Mandatory categories: Source/Contract, Ownership, Master, Relational Continuity,
Workflow, Exception, Reporting, KPI, Dashboard, Safety, Supplemental readiness.

Unknown GAP codes fail closed. Quick analytics scope is intentionally zero and therefore
does not receive fabricated report/KPI/dashboard evidence.






## 19.0.1.0.20 human-readable blocking projection
Validate persists immutable PASS/WARN/FAIL/GAP lines under a fresh `validation_token`, writes the first blocker into `failure_step`, writes all blocker messages into `failure_message`/`readiness_summary`, and opens the exact current-token evidence action. Failed runs default-filter to `FAIL`, eliminating silent Failed/Blocked status without inspectable evidence.


