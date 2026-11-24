
# FleetOne Contract — UI/UX Matrix

| Model / extension | List | Form | Search | Extra | Enterprise interaction |
|---|---:|---:|---:|---|---|
| `fleetone.contract` | Yes | Yes | Yes | Kanban/Calendar/Pivot/Graph | Statusbar; Activate/Hold/Resume/Expire/Renew/Close; 11 smart buttons; Assign Units/Counterparty/Print body actions |
| `fleetone.contract.line` | Yes | Yes | Yes | Pivot/Graph | Open Tracker Rate / Tool Kit row actions |
| `fleetone.contract.vehicle` | Yes | Yes | Yes | Calendar | Make Primary, Close Coverage, Open Unit |
| `fleetone.contract.event` | Read-only | Read-only | Yes | n/a | Open Contract / Unit |
| `fleetone.contract.type` | Yes | Yes | Yes | n/a | Manager setup |
| `fleetone.contract.stage` | Yes | Yes | Yes | n/a | Manager setup |
| Vehicle | inherited | inherited | predecessor | n/a | Contracts + Primary Contract smart buttons |
| Partner | inherited | inherited | standard | n/a | Contracts smart button |
| Vendor Contract | inherited | inherited | predecessor | n/a | Create/Open Enterprise Contract |
| Tracker Unit/History | inherited | inherited | predecessor | n/a | Current Contract + commercial bridge |
| Assignment/Trip/Repair/Tool/Purchase | inherited | inherited | predecessor | n/a | Contract reference/navigation |

