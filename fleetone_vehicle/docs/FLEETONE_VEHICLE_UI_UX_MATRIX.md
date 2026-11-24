



# FleetOne Vehicle UI/UX Matrix

| Model / surface | Form | List | Search | Statusbar | Action button | Smart button | One2many button |
|---|---|---|---|---|---|---|---|
| `fleet.vehicle` | inherited professional Fleet form | inherited Fleet list | inherited Fleet search | real lifecycle | Put In Service / OOS / Reactivate / Retire / Mark Sold / Change Unit ID | Pictures / Files / Cost Analytics / Audit | Picture row Open |
| `fleetone.vehicle.condition` | yes | yes | yes | not applicable | no decorative action | n/a | n/a |
| `fleetone.vehicle.picture` | yes + chatter | yes | yes | not applicable | Open Record | navigated from Unit | Open row button |
| Change Unit ID wizard | modal | n/a | n/a | n/a | Change Unit ID | n/a | n/a |

Search coverage includes Unit ID, equipment serial, condition, vendor, owner, lifecycle filters and group-bys.





