# FleetOne Base — Feature Preservation Matrix

| Area | Original active capability | Corrected decision | Evidence / note |
|---|---|---|---|
| 10 Base master models | Present | KEEP_AND_HARDEN | All original model identities, fields and methods retained; enterprise views added/reworked. |
| Master code normalization/search | Present | KEEP_AND_HARDEN | Odoo 19 display-name and name-search API, uppercase codes, uniqueness backstop. |
| Master replacement/delete | Present | KEEP_AND_HARDEN | Controlled manager-only Replace & Delete workflow; no silent reference loss. |
| Company/shared master scope | Present | KEEP_AND_HARDEN | Allowed companies + `company_id=False` reference data. |
| `fleet.vehicle` Unit Master extension | Present | KEEP_AND_HARDEN | Original Base fields/hooks retained; Odoo Fleet remains the single Unit master. |
| Partner FleetOne roles/defaults | Present | KEEP_AND_HARDEN | Existing fields retained and exposed in partner UI. |
| Company/System Control | Present | KEEP_AND_HARDEN | Existing fields retained; company-specific defaults are true related company settings. |
| Sequence mixins/data | Present | KEEP_AND_HARDEN | Existing sequence contracts retained; empty legacy XML repaired. |
| Stage mixins | Present | KEEP_AND_HARDEN | Existing API retained; invalid default fixed; legacy SQL declaration replaced. |
| Audit mixin/log | Present | KEEP_AND_HARDEN | Existing audit fields/methods retained; audit log made backend-immutable. |
| Mail helper mixin | Present | KEEP | Existing active source retained. |
| Global Wizard | Present | KEEP_AND_HARDEN | Activation/deactivation/company assignment retained; arbitrary method call is now explicit allowlist only. |
| Security groups/ACL/rules | Present | REWRITE_WITHOUT_FUNCTION_LOSS | Original stable role/XML-ID contracts preserved where referenced; generic internal-user full CRUD removed as a security defect. |
| Mail templates/cron/categories | Present | KEEP_AND_HARDEN | Loaded templates use current expression syntax; data remains upgrade-safe. |
| Demo records | Present | MOVE_WITHOUT_LOSS | Same demo feature moved from normal `data` load to manifest `demo` phase. |
| `data/99_fleetone_mail_templates.xml` | Active by filename rule but unmanifested duplicate | KEEP_AS_NON_LOADED_REFERENCE | File retained as valid no-op compatibility reference; canonical template ID remains loaded from the proper file. |
| Highway Tax monthly rates | Missing implementation gap vs FleetWise | ADD_TO_COMPLETE_BLUEPRINT | Real monthly-rate model/action/smart-button/One2many added. |
| Unit ID integrity | Field existed, enforcement incomplete | KEEP_AND_HARDEN | Uppercase normalization, max length, company uniqueness, lifecycle/physical value validation. |

No source feature is declared runtime-proven here. `ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` is a source/static preservation result and does not replace install/upgrade tests.
