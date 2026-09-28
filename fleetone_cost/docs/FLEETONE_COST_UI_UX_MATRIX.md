# FleetOne Cost — UI/UX Matrix Per Model

| Model | Form | List | Search | Enterprise UX |
|---|---:|---:|---:|---|
| `fleetone.cost.code` | Yes | Yes | Yes | 3 smart buttons, chatter, review/accounting policy |
| `fleetone.cost.dimension` | Yes | Yes | Yes | archive ribbon, grouping |
| `fleetone.cost.tag` | Yes | Yes | Yes | manager setup |
| `fleetone.cost.analytics` | Yes | Yes | Yes | pivot/graph, Source Records smart button, Recompute, Lock/Unlock |
| `fleet.vehicle.log.services` | inherited | inherited | inherited + Cost additions | native statusbar, Generate Ref, Alert, Analytics body button |
| `fleet.vehicle.log.contract` | inherited | inherited | inherited + Cost additions | native statusbar, Generate Ref, Alert, Analytics body button |
| `res.company` | standard | standard | standard | company settings owner |
| `res.config.settings` | inherited | N/A | N/A | FleetOne Cost settings |
| recompute wizard | modal | N/A | N/A | manager Recompute action |

One2many row button: **N/A by semantic review**. The original Cost scope has no owned line model with a meaningful row action, so no fake child model was added.

