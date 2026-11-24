
# FleetOne Tickler — UI/UX Matrix

| Model / extension | List | Form | Search | Other | Enterprise interaction |
|---|---:|---:|---:|---|---|
| `fleetone.vehicle.tickler` | Yes | Yes | Yes | Kanban, Calendar, Pivot, Graph | Statusbar; Open/Resolve/Cancel/Reopen; Unit/Repair/History/Source smart buttons; Repair Handoff + Print body buttons. |
| `fleetone.vehicle.tickler.category` | Yes | Yes | Yes | — | Maintainable configuration master. |
| `fleetone.vehicle.tickler.template` | Yes | Yes | Yes | — | Ticklers smart button; timing/work defaults. |
| `fleetone.tickler.event` | Yes read-only | Yes read-only | Yes | — | Open Tickler/Source actions; immutable evidence. |
| `fleet.vehicle` extension | inherited | inherited | inherited | — | Open/Due smart buttons; Report Finding body action; protected One2many with Resolve row button. |
| `fleetone.pm.repair.code` extension | inherited | inherited | inherited | — | Tickler smart button. |
| `res.config.settings` | — | inherited | — | — | Tickler timing/activity settings within FleetOne app. |
| Close wizard | — | modal | — | — | Controlled resolution evidence. |
| Pre-trip finding wizard | — | modal | — | — | Fast operational finding capture. |
| Repair package + line | embedded | modal | — | — | Select All/Clear All, row Open Tickler, Prepare Handoff. |



