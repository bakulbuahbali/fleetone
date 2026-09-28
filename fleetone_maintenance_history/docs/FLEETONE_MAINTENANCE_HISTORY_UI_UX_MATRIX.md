# UI / UX Matrix

| Model | List | Form | Search | Analysis | Enterprise actions |
|---|---|---|---|---|---|
| Maintenance History | yes | yes | yes | kanban/pivot/graph | Open RO, Open Workshop, Unit, Jobs, Labor, Parts, Part Tx, Update Log, Meter, Print, Rebuild |
| History Repair Code | yes | yes | yes | via main pivot/graph | Open History, Open Source Job; embedded Labor/Parts |
| History Labor/Vendor | yes | yes | yes | group by unit/type/mechanic/vendor | Open History, Open Source Labor |
| History Part | yes | yes | yes | group by unit/part/vendor/state | Open History, Open Source Part, Open Picking |
| Saved Filter | yes | yes | yes | n/a | Review Results |
| Quick Review wizard | modal | modal | n/a | n/a | Apply + optionally save |
| Bulk Print wizard | modal | modal | n/a | n/a | Summary/Detail report |
| Repair Order extension | inherited | inherited | existing Repair search | existing Repair analysis | History smart button + Refresh History |
| Workshop Order extension | inherited | inherited | existing Workshop search | existing Workshop analysis | History smart button |
| Unit extension | inherited | inherited | existing Unit search | lifetime cost/count | Maintenance History smart button |

## Form design intent

The main `FleetWise Review` page intentionally keeps the source hierarchy visible in one screen: Repair Order/Unit and cost/meter context, Repair Codes, then Labor/Vendor and Parts. Separate tabs carry Workshop and audit/sync evidence so the primary review remains readable.

