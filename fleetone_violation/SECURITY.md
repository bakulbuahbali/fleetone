# FleetOne Violations Security

UI visibility is never authorization. ACLs, record rules, and backend methods are authoritative.

Roles: Viewer reads; User creates/edits Draft/Review and submits review/appeal; Officer confirms, decides appeals, posts settlement evidence, marks Paid, and closes; Auditor reads immutable evidence; Manager controls reset/cancel/reassignment/setup; Administrator adds FleetOne Admin scope.

Lifecycle/evidence fields cannot be forged by normal RPC/import. Point ledger and audit events are created only with a module-private non-serializable capability token and cannot be deleted. Posted settlements are immutable. Driver/Unit identity locks after confirmation.

Recommended sanctions never mutate Driver lifecycle. Payroll references never create salary deductions or accounting entries.
