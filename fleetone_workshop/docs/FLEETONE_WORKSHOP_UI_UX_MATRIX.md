# FleetOne Workshop — UI/UX Matrix

| Model | List | Search | Form | Analytics | Enterprise interaction |
|---|---:|---:|---:|---|---|
| Workshop Site | Yes | Yes | Yes | — | Bays/Open Orders smart buttons, embedded Bays/Shifts/Teams |
| Workshop Bay | Yes | Yes | Yes | — | Active Order smart/row action |
| Workshop Shift | Yes | Yes | Yes | — | Capacity hours |
| Workshop Skill | Yes | Yes | Yes | — | Human-readable skill master |
| Workshop Team | Yes | Yes | Yes | — | Assignment smart button, members/skills |
| Workshop Order | Yes | Yes | Yes | Kanban/Calendar/Pivot/Graph | Statusbar; Plan/Ready/Start/QA/Complete; 7 smart buttons; body actions; assignment/part/estimate/QA row buttons |
| Assignment | Yes | Yes | Yes | Calendar/Pivot/Graph | Statusbar; Ready/Start/Pause/Done/Cancel; Time button; Repair/Workshop navigation |
| Time Entry | Yes | Yes | Yes | Pivot/Graph | Statusbar; Stop/Submit/Approve/Void; Repair Labor navigation |
| Part Request | Yes | Yes | Yes | — | Statusbar; Submit/Approve/Prepare/Sync/Cancel; One2many Part/Repair-Part buttons |
| Part Request Line | Embedded | Yes | embedded | — | Part and Repair Part navigation |
| Estimate | Yes | Yes | Yes | — | Statusbar; refresh/submit/approve/reject/print |
| QA Item | Yes | Yes | Yes | — | Manager master |
| QA Check | Yes | Yes | embedded/read form | — | Pass/Fail/N/A/reset with backend gates |
| Workshop Event | Read-only | Yes | Read-only | — | immutable evidence + Workshop navigation |
| Repair Order | inherited | existing | inherited | existing | Send/Open Workshop + Workshop smart button |
| Repair Job | inherited | existing | inherited | existing | Workshop assignment smart button |
| Fleet Unit | inherited | existing | inherited | existing | Workshop/Open Shop smart buttons |
| Driver/Mechanic | inherited | existing | inherited | existing | Skills, approved hours, assignment smart button |
| Settings | — | — | inherited | — | Default Site/Shift, overdue activity |

