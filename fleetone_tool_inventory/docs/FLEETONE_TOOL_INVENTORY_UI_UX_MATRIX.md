# FleetOne Tool Inventory — UI/UX Matrix

| Model | Search | List | Form | Extra | Actions |
|---|---:|---:|---:|---|---|
| `fleetone.tool.inventory` | Yes | Yes | Yes | Kanban, Pivot, Graph | Statusbar; Available/Maintenance/Lost/Recover/Retire/Reset; smart Movement/Inspection/Calibration/Audit/Assignment/Employee/Unit; body Move/Inspect/Calibrate/Refresh/Print |
| `fleetone.tool.category` | Yes | Yes | Yes | — | Manager configuration |
| `fleetone.tool.movement` | Yes | Read-only | Read-only | Pivot, Graph | Open Tool |
| `fleetone.tool.inspection` | Yes | Yes | Yes | Calendar | Load Checklist, Complete, Cancel, Open Tool |
| `fleetone.tool.calibration` | Yes | Yes | Yes | Calendar | Complete, Cancel, Open Tool |
| `fleetone.tool.physical.count` | Yes | Yes | Yes | — | Start, Confirm, Cancel; One2many Open Tool |
| `fleetone.tool.event` | Yes | Read-only | Read-only | — | Open Tool |
| Move/Inspection/Calibration wizards | — | — | Modal | — | Explicit Confirm/Cancel |
| `hr.employee` | inherited | inherited | inherited | — | Tool Inventory smart button |
| `fleet.vehicle` | inherited | inherited | inherited | — | Tool Inventory smart button |
| `fleetone.tracker.unit` | inherited | inherited | inherited | — | Tool Inventory smart button |
