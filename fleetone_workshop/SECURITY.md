# FleetOne Workshop Security

Security is enforced in both ACL/rules and backend workflow methods. Button visibility is only UX.

Roles: Viewer → Technician / Planner → Supervisor; Auditor is read/audit focused; Manager combines Supervisor + Auditor + Repair Manager; Administrator combines Workshop Manager + FleetOne Admin.

Technicians can mutate only their own assignments/time unless they also hold Supervisor. Planner actions own scheduling and staging. Supervisor approves time/parts/estimates/QA. Manager owns resource masters and exceptional cancellation/reset. Immutable Workshop Events have no ordinary create/write/unlink ACL and can only be appended through a private in-process token service.

Company record rules apply to every company-scoped Workshop model. Shared QA definitions may have no company; all transactional evidence is company-scoped. Workshop roles imply the minimum Repair roles required for one-way owner service calls; Workshop never bypasses Repair backend rules.

