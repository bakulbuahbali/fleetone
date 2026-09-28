# FleetOne PM — UI/UX Matrix

| Model / extension | Search | List | Form | Kanban | Pivot/Graph | Enterprise actions / navigation |
|---|---:|---:|---:|---:|---:|---|
| `fleetone.pm.repair.code` | Yes | Yes | Yes | N/A | N/A | Template + Unit Schedule smart buttons |
| `fleetone.pm.group.line` | Yes | Yes | Yes | N/A | N/A | row Open Repair Code / Unit Schedules |
| `fleetone.pm.group` extension | Base search extended | Base list extended | Base form extended | N/A | N/A | Template/Units/Schedules/Due smart buttons; Create/Update header/body action; editable Manager + readonly Viewer template One2many |
| `fleetone.vehicle.pm.schedule` | Yes | Yes | Yes | Yes | Yes / Yes | statusbar; Refresh/Complete/Suspend/Resume/Cancel; Set Last Service Baseline; Unit/Group/Repair/History/Meter/Fuel smart buttons; Service Package/Print/Recalculate body actions; history row navigation |
| `fleetone.pm.completion` | Yes | Yes | read-only Yes | N/A | Yes / Yes | Baseline-vs-Completion badge; Unit/Schedule/Source navigation; immutable form |
| `fleet.vehicle` extension | inherited | inherited | inherited | inherited | N/A | PM Schedules/Due/History smart buttons; PM tab; Create/Update action |
| `fleetone.tracker.unit` extension | inherited | inherited | inherited | N/A | N/A | Due PM smart button |
| `fleetone.meter.replacement` extension | inherited | inherited | inherited | N/A | N/A | PM Schedules smart button + Check PM Continuity body action |
| `res.config.settings` extension | N/A | N/A | inherited | N/A | N/A | Fuel/Other buffers + group-change auto-sync |
| Sync / Complete / History Baseline / Service Package wizards | N/A | embedded where applicable | modal forms | N/A | N/A | bounded operations; completion/package One2many row navigation |

