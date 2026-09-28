

# Ownership / Reset Policy Matrix

| Ownership | Meaning | Reset |
|---|---|---|
| `created_owned` | exact record created by Dataset | fixed adapter only |
| `side_effect_owned` | exact owner side effect | owner/cascade adapter only |
| `reference_only` | pre-existing/shared or reusable Foundation anchor | never delete |
| `retained_immutable` | owner evidence cannot be deleted | retain + report |
| terminal `reset_deleted` | exact target removed | no action |
| terminal `cascade_deleted` | exact child removed by parent | no action |
| `reset_blocked` | owner contract prevents safe reset | block |

Quick requires zero retained and zero blocked. Enterprise profiles may honestly block
Reset/Rebuild when managed Units/activated Drivers or immutable evidence are present.
## Quick exact ownership shape 19.0.1.0.19
Quick acceptance expects exactly **55** active `created_owned` / `side_effect_owned` slots after Generate. Reference-only Foundation anchors are outside that count and must remain active/preserved. Reset may not infer ownership from company/name/date; every slot must resolve through its fixed code-owned adapter.



## Quick exact ownership distribution 19.0.1.0.20
Quick requires exactly **55** active owned/side-effect slots: **48 `created_owned` and 7 `side_effect_owned`**. The seven side-effect rows are Purchase Order Line (1), Tickler created event (1), Tool created events (2), Tool Assignment created event (1), Assignment created history (1), and Trip created event (1). All seven are `CASCADE_RESETTABLE` and require exact parent/provenance evidence.





## 19.0.1.0.31 Purchase owner lifecycle closure
Quick `standard.purchase.order` remains `created_owned / OWNER_ACTION_THEN_RESETTABLE`. A Draft RFQ is never unlinked directly: the fixed adapter calls the public owner `button_cancel()` first, verifies state `cancel`, then unlinks the exact registry target. Its `purchase.order.line` remains `side_effect_owned / CASCADE_RESETTABLE` and is only verified after parent deletion.


## 19.0.1.0.32 Reset Preview action-vocabulary closure

Purchase Order remains `OWNER_ACTION_THEN_RESETTABLE` and still executes public owner `button_cancel()` before exact unlink. Preview now represents that lifecycle explicitly as `owner_cancel_then_unlink`. The Preview Selection, producer emissions, fingerprint materialization, and reset-execution vocabulary are cross-checked; an unregistered action fails closed before transient preview-line creation. No production sequence, predecessor ACL/rule, or business payload contract is changed.


