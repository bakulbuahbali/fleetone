
# FleetOne Supplies — UI/UX Matrix

| Model / extension | List | Form | Search | Kanban/Pivot/Graph | Action / Statusbar / Smart / Body / One2many | Decision |
|---|---:|---:|---:|---|---|---|
| `fleetone.supplies.tx` | Yes | Yes | Yes | Kanban | Statusbar; Check Availability; Mark Ready; Post; Sync; Cancel/Reset; 5 smart buttons; Create Similar; Print Issue Note; chatter | Primary transaction workbench. |
| `fleetone.supplies.tx.line` | Yes + embedded | Embedded form | Yes | Pivot + Graph | Row buttons: Part, Source Inventory, Stock Move | Operational detail and analytics. |
| `res.config.settings` | N/A | Inherited | N/A | N/A | Source, Consumption Location, Cost Code, Unit requirement | Manager policy; not a separate config master. |
| `stock.picking` | Standard | Inherited | Standard | Standard | Smart back-navigation to Supplies for Supplies User | Physical evidence navigation. |
| `fleetone.driver` | Existing | Inherited | Existing | Existing | Supplies Issues smart button + count | Recipient history without duplicate Employee UI. |
| `fleet.vehicle` | Existing | Inherited | Existing | Existing | Supplies Issues smart button + count | Optional Unit history without duplicate Unit UI. |
| `fleetone.part` | Existing | Inherited | Existing | Existing | Supplies Issues smart button + count | Part usage history without duplicate Part UI. |

## Enterprise form decisions

- Editable business identity is concentrated in Draft; Ready and later states lock recipient/source/context and lines in backend as well as UI.
- Posting evidence is separated into its own notebook page and appears only for Waiting Stock/Posted states.
- Cost evidence is visible only to Supplies Manager/Auditor roles.
- Consumption Location is manager-visible because it is a controlled stock-policy field, not everyday operator input.
- One2many buttons exist only where a real backend navigation action is useful.
- Kanban is retained from the original design contract for at-a-glance transaction browsing; Pivot/Graph are line-centric because Parts/quantity/cost tags are the meaningful analysis grain.

