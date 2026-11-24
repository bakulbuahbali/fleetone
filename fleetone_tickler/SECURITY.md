
# FleetOne Tickler Security

Tickler security is enforced in the backend, not by hidden buttons.

- **Viewer**: read Ticklers, configuration references and immutable history.
- **User**: Viewer plus create/update and controlled Open/Resolve/Cancel workflows.
- **Auditor**: Viewer plus FleetOne audit role; no normal Tickler mutation.
- **Manager**: User + Auditor; manages categories/templates, may reopen records and perform the narrowly permitted safe delete path.
- **Administrator**: Manager plus FleetOne administration.

Operational Ticklers and event history are company-bound. Category/template masters may be shared (`company_id=False`) or company-specific. Unit, Repair Code, Category and Template company compatibility is checked in Python in addition to UI domains.

`fleetone.tickler.event` cannot be created directly from RPC/import and cannot be edited. Controlled workflows use an opaque process-local capability. A second private capability is reserved for the later transaction owner; its narrow sudo path is reachable only after identity comparison with that in-process object and records the original actor.



## Controlled baseline-event deletion

`fleetone.tickler.event` grants the Tickler Manager a narrowly scoped **read + unlink** ACL solely so the Tickler parent's controlled delete path can complete. This does not make event history user-deletable: `FleetOneTicklerEvent.unlink()` still rejects every call that does not carry the owner's process-local `_TICKLER_INTERNAL_TOKEN`. The parent supplies that capability only after enforcing its Draft/Cancelled and lifecycle-history checks.

