# FleetOne Compliance — UI/UX Matrix Per Model

| Model / extension | List | Form | Search | Extra analysis | Enterprise actions |
|---|---:|---:|---:|---|---|
| `fleetone.compliance.category` | Yes | Yes | Yes | — | Open Requirements |
| `fleetone.compliance.requirement` | Yes | Yes | Yes | — | Open Tasks; embedded Checklist library |
| `fleetone.compliance.checklist` | Yes | Yes | Yes | — | Open Requirement |
| `fleetone.compliance.task` | Yes | Yes | Yes | Kanban, Calendar, Pivot, Graph | Statusbar; Submit/Evaluate/Review/Compliant/Non-Compliant/Waive/Close/Reopen; Target/Requirement/Audit/Finding/Event smart navigation; body governed action |
| `fleetone.compliance.audit` | Yes | Yes | Yes | Kanban, Calendar | Statusbar; Plan/Prepare/Start/Complete/Cancel/Issue Certificate/Print; Target/Findings/Certificates smart buttons; per-check One2many row actions |
| `fleetone.compliance.audit.line` | Yes | Yes | Yes | — | Pass/Observation/N/A/Fail & Create Finding; Open Task/Finding |
| `fleetone.compliance.violation` | Yes | Yes | Yes | Kanban, Calendar, Pivot, Graph | Statusbar; Investigate/Corrective Action/Verify/Close/Waive; Task/Audit/Event navigation |
| `fleetone.compliance.incident` | Yes | Yes | Yes | Kanban, Calendar | Statusbar; Investigate/Contain/Close; Open Repair |
| `fleetone.compliance.policy` | Yes | Yes | Yes | — | Statusbar; Approve/Activate/Supersede/Retire/New Version |
| `fleetone.compliance.certification` | Yes | Yes | Yes | Calendar | Statusbar; Issue/Suspend/Resume/Revoke; Audit/Print |
| `fleetone.compliance.event` | Read-only | Read-only | Yes | — | Open source record only |
| `fleet.vehicle` | inherited | inherited | predecessor | — | Compliance/Findings smart buttons; Assign Requirements body action |
| `fleetone.driver` | inherited | inherited | predecessor | — | Compliance/Findings smart buttons; Assign Requirements |
| `hr.employee` | inherited | inherited | standard | — | Compliance/Findings smart buttons; Assign Requirements |
| `fleetone.tracker.unit` | inherited | inherited | predecessor | — | Compliance smart button + bridge summary |
| `fleetone.contract` | inherited | inherited | predecessor | — | Compliance Task smart button |
| `fleetone.insurance.policy` | inherited | inherited | predecessor | — | Compliance Task smart button |
| `fleetone.repair.order` | inherited | inherited | predecessor | — | Incident smart button + Report Compliance Incident |
| 5 Compliance wizards | — | Modal | — | — | Explicit confirm/cancel governed actions |

Gantt, map or custom JavaScript is not fabricated merely to look advanced. UI
components exist only where a real business operation supports them.

