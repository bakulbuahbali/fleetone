
# FleetOne Vendor — Feature Preservation Matrix

| Original active capability | Corrected decision | Evidence |
|---|---|---|
| Vendor profile / Vendor Code | KEEP_AND_HARDEN | Original `fleetone.vendor` identity, fields, methods, XML IDs preserved; code normalization + company coherence added. |
| `res.partner` vendor identity/contact | KEEP | `partner_id` remains authoritative identity/contact; related contact/address fields preserved. |
| Price Level | KEEP_AND_HARDEN | Labor rate, both original markup fields, bounds/effective dates/helpers preserved; duplicate markup values synchronized on writes. |
| Terms | KEEP_AND_HARDEN | Original due/grace/discount/late-fee helpers preserved; seed due-day semantics corrected; Odoo payment-term bridge added. |
| Vendor Tax Code | KEEP_AND_HARDEN | Original labor/part rates preserved; Odoo purchase-tax/fiscal-position and Base Tax bridges added. |
| Contract / SLA | KEEP_AND_HARDEN | All original lifecycle fields/actions preserved; backend manager governance, contract sequence, line row action added. |
| ZIP Coverage | KEEP_AND_HARDEN | All original single/range/radius fields and match helper preserved; duplicate model declaration consolidated without field/method loss. |
| Simple vendor rating | KEEP | Original compact `fleetone.vendor.rating` retained for vendor profile aggregation. |
| Service Rating | KEEP_AND_HARDEN | Original weighted criteria/workflow/source hooks preserved; professional workflow UI and manager approval boundary added. |
| Vendor History | KEEP_AND_HARDEN | Original event types/source hooks/timeline helper preserved; confirmed history protected as append-oriented evidence. |
| Partial ZIP vendor lookup | KEEP_AND_HARDEN | Original `find_vendors_by_zip` retained and made prefix-oriented; professional FleetWise-style locator wizard added. |
| Purchase Order / Receipt smart actions | KEEP_AND_HARDEN | Original actions preserved; counts no longer use unrestricted `sudo()`. |
| Integration mixin | KEEP_AND_HARDEN | All original fields/methods preserved, attached to Vendor, public write helpers manager-protected. |
| Sequences | KEEP_AND_HARDEN | All original sequence XML IDs preserved; Odoo-safe `number_next`; contract sequence now used. |
| Cron declarations | KEEP_AND_HARDEN | All four original cron XML IDs preserved; missing Python entry points implemented with non-destructive behavior. |
| Original ACL XML IDs | KEEP_AND_HARDEN | All 9 original IDs preserved but reassigned from generic full CRUD to role-appropriate rights. |
| Original actions/menus/views | KEEP_AND_HARDEN | All parsable original XML IDs preserved; forms/lists/searches rewritten to enterprise Odoo 19 UI. |
| Empty `wizard_views.xml` | REPAIR_WITHOUT_LOSS | Original active empty/invalid XML file repaired and now owns the Vendor ZIP Locator wizard. |

No runtime claim is made by this matrix.

