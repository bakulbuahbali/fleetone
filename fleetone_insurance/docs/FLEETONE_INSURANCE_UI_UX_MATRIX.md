# FleetOne Insurance — UI/UX Matrix Per Model

| Model | Search | List | Form | Analysis / extra | Enterprise actions |
|---|---:|---:|---:|---|---|
| `fleetone.insurance.policy` | Yes | Yes | Yes | Kanban, Calendar, Pivot, Graph | statusbar; Activate/Suspend/Resume/Expire/Renew/Close/Cancel; smart Units/Coverage/Claims/Endorsements/Premiums/Documents/Purchases/Audit/Renewals/Contract; body Register Claim/Create Endorsement/Print; Unit/Premium One2many actions |
| `fleetone.insurance.claim` | Yes | Yes | Yes | Kanban, Calendar, Pivot, Graph | statusbar; Submit/Survey/Approve/Reject/Paid/Close/Print; Policy/Unit/Repair/Cost/Documents/Purchases/Audit smart navigation; Claim Cost One2many actions |
| `fleetone.insurance.coverage` | Yes | Yes | Yes | — | Manager-maintained Coverage master |
| `fleetone.insurance.policy.coverage` | Yes | Yes | Yes | — | open Policy / Coverage navigation |
| `fleetone.insurance.policy.vehicle` | Yes | Yes | Yes | Calendar | Make Primary, Close Coverage, Open Unit |
| `fleetone.insurance.premium` | Yes | Yes | Yes | Pivot, Graph | Mark Paid / Reset Payment Evidence |
| `fleetone.insurance.endorsement` | Yes | Yes | Yes | — | statusbar; Approve / Apply / Cancel / Open Policy |
| `fleetone.insurance.claim.cost` | Yes | Yes | Yes | Pivot, Graph | Open Claim / Vendor navigation |
| `fleetone.insurance.claim.event` | Yes | Yes read-only | Yes read-only | — | Open Policy / Claim only |
| Renewal / Claim / Endorse wizards | — | — | modal | — | explicit Confirm/Cancel |
| Unit, Partner, Tracker, Document, Repair, Contract, Purchase | inherited | inherited | inherited | predecessor-owned | contextual Insurance smart/body navigation only |

