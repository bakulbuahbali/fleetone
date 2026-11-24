



# FleetOne Trip Security

UI visibility is not authorization. ACLs, company record rules and backend
methods are authoritative.

Trip Viewer is read-only. Trip User may plan and execute governed Trip work,
stops, manifest and inspection drafts. Trip Auditor reads evidence. Trip Manager
controls cancellation, expense approval/rejection and configuration. Trip
Administrator adds FleetOne Administrator scope.

Lifecycle fields, start/end meter evidence, tracker snapshots, posted inspection
evidence, expense approval evidence and Trip Event records cannot be forged by
ordinary RPC/import. A module-private non-serializable token is used only for
controlled internal writes. `sudo()` is restricted to immutable Trip Event
creation; Trip never uses elevated rights to create Meter, Fuel, Assignment or
Tickler business records.

Inspection failures may create a canonical Tickler only when the calling user
also has the Tickler User role. This intentionally preserves the source owner's
security boundary.




