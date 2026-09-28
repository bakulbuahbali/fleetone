

# Model Ownership / Reset Policy Matrix

| Ownership / strategy | Meaning | Reset behavior |
|---|---|---|
|created_owned / DIRECT_RESETTABLE|Dataset created exact business record|fixed literal adapter may unlink only exact registered record|
|created_owned / OWNER_ACTION_THEN_RESETTABLE|Owner workflow must return record to safe state first|public owner action, then exact unlink|
|side_effect_owned / CASCADE_RESETTABLE|Owner created exact side effect as parent consequence|never direct-delete child; delete parent then verify disappearance|
|reference_only / REFERENCE_ONLY|Existing/shared/default source record|never delete or rebind to owned payload|
|retained_immutable / IMMUTABLE_RETAINED|Owner refuses delete|retain and disclose; may block same-Dataset Rebuild|
|owned / RESET_UNSUPPORTED|Ownership exists but safe deletion is not proven|block/reset-partial; never broad delete|

Quick Foundation is reusable infrastructure and is not Dataset-owned reset payload. Stable Dataset logical keys rebind only after the prior exact target is proven absent and the registry row is in `reset_deleted`/`cascade_deleted`.
## Quick exact ownership shape 19.0.1.0.19
Quick acceptance expects exactly **55** active `created_owned` / `side_effect_owned` slots after Generate. Reference-only Foundation anchors are outside that count and must remain active/preserved. Reset may not infer ownership from company/name/date; every slot must resolve through its fixed code-owned adapter.






## 19.0.1.0.31 Purchase owner lifecycle closure
Quick `standard.purchase.order` remains `created_owned / OWNER_ACTION_THEN_RESETTABLE`. A Draft RFQ is never unlinked directly: the fixed adapter calls the public owner `button_cancel()` first, verifies state `cancel`, then unlinks the exact registry target. Its `purchase.order.line` remains `side_effect_owned / CASCADE_RESETTABLE` and is only verified after parent deletion.


## 19.0.1.0.32 Reset Preview action-vocabulary closure

Purchase Order remains `OWNER_ACTION_THEN_RESETTABLE` and still executes public owner `button_cancel()` before exact unlink. Preview now represents that lifecycle explicitly as `owner_cancel_then_unlink`. The Preview Selection, producer emissions, fingerprint materialization, and reset-execution vocabulary are cross-checked; an unregistered action fails closed before transient preview-line creation. No production sequence, predecessor ACL/rule, or business payload contract is changed.


