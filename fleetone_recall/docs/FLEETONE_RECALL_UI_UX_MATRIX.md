# FleetOne Recall — UI/UX Matrix Per Model

| Model / extension | Form | List | Search | Analytics | Enterprise actions |
|---|---:|---:|---:|---|---|
| `fleetone.recall.campaign` | Yes | Yes | Yes | Kanban | real statusbar; Select Units; Ready; Generate; Sync; Close/Cancel; smart buttons; print body buttons |
| `fleetone.recall.unit.line` | Yes | Yes | Yes | Pivot + Graph | Generate; Open Action; Unit; Sync; manager Skip; list bulk generation |
| `fleetone.recall.event` | Read-only | Read-only | Yes | — | Open Campaign / Source; immutable |
| `fleet.vehicle` extension | inherited | existing | existing | — | Recalls + Open Recalls smart buttons; Recall Summary tab |
| `fleetone.repair.order` extension | inherited | existing | existing | existing | Recall Campaign smart navigation; provenance group |
| `fleetone.vehicle.tickler` extension | inherited | existing | existing | existing | Recall Campaign smart navigation; provenance group |
| `fleetone.maintenance.history` extension | inherited | existing | existing | existing | Recall Campaign smart navigation; provenance group |
| Select Units wizard | modal | — | — | — | filters + Select All Eligible + Add Selected |
| Generate Actions wizard | modal | — | — | — | canonical RO/Tickler options + generation |
| Skip Unit wizard | modal | — | — | — | manager-only reasoned exception |
| Close wizard | modal | — | — | — | manager-only Close/Cancel with required reason |

Search views are mandatory for each independently browsed Recall persistent model. UI groups only improve usability; backend authorization remains authoritative.

