# FleetOne Component Security

Security is enforced by ACLs, allowed-company record rules, and backend method authorization. UI groups and hidden buttons are usability controls only.

## Roles

- **Component User** — read component masters and operational history; implies FleetOne User.
- **Component Installer** — execute controlled component lifecycle, record component readings/events/documents, and use bounded Stock/Maintenance bridges; implies FleetOne Workshop.
- **Component Auditor** — read lifecycle evidence; implies FleetOne Audit Manager.
- **Component Manager** — configuration administration plus Installer/Auditor capabilities; implies FleetOne Manager.

The four original `fleetone_component_group_*` XML IDs are retained as compatibility groups that imply the canonical `group_fleetone_component_*` roles. The original duplicate rule XML IDs are retained as **inactive** compatibility records. They do not participate in authorization.

## Lifecycle authority

Direct writes to `state`, `vehicle_id`, install/remove dates, lifecycle readings, and lifecycle notes are rejected by the model. Receive, Install, Remove, Replace, and Scrap methods validate role, company, Unit eligibility, and chronology and then write under a private internal context before creating immutable event evidence.

A physical component with lifecycle/event/reading/document history cannot be deleted. Historical events and component readings cannot be deleted and cannot be rewritten through ordinary ORM/RPC calls.

## Multi-company

Operational registries, events, readings, attachments, and Unit Component compatibility records are restricted to `company_ids`. Configuration masters can be company-specific or intentionally shared (`company_id=False`). Installation across companies is rejected in backend validation.

## Integration safety

Stock and Maintenance bridge fields do not grant component permissions. A component-linked stock/maintenance operation requires Component Installer rights in backend code. The bridge can record evidence but cannot bypass the canonical lifecycle methods.




