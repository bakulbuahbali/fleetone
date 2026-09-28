# FleetOne Workshop — Feature Preservation Matrix

The authoritative implementation baseline is the latest active `fleetone_workshop` source supplied by the user, excluding every basename that starts with digit `0`. The original executable addon is mostly Odoo tutorial scaffold; its `docs/folder_file_structure.md` and active manifest description carry the meaningful Workshop design intent. No intent is silently discarded.

| Original active capability / intent | Decision | Final owner / implementation |
|---|---|---|
| Workshop / Work Order lifecycle | MERGE_WITHOUT_LOSS | `fleetone_repair` remains canonical Repair Order; `fleetone.workshop.order` is one-to-one internal execution/capacity layer. |
| Diagnose / Estimate / Approve / In Progress / QA / Close intent | KEEP_AND_HARDEN | Workshop planning, estimate, assignments, QA and completion; final maintenance closure remains Repair owner workflow. |
| Job/task per mechanic | KEEP_AND_HARDEN | `fleetone.workshop.assignment` points to canonical `fleetone.repair.job`. |
| Mechanic timesheet/productivity | KEEP_AND_HARDEN | `fleetone.workshop.time.entry`; approved time becomes canonical `fleetone.repair.labor`. |
| Bay / shift capacity | KEEP_AND_HARDEN | Site/Bay/Shift/Team/Skill resources, mechanic overlap and true multi-unit bay-capacity checks. |
| Part request / usage | MERGE_WITHOUT_LOSS | Workshop Part Request stages demand; approval creates canonical `fleetone.repair.part`; Repair + Odoo Stock own physical movement/evidence. |
| Inventory quantity / average cost | REUSE_OWNER | `fleetone.inventory.master` is read for location-specific average cost; no `fleetone.part` cost duplicate is invented. |
| Part return / claim vendor | DEFER_WITH_CONTRACT | Physical return remains canonical Repair/Odoo Stock; vendor claim/commercial process is not duplicated in Workshop. |
| Estimate / quotation | KEEP_AND_HARDEN | Versioned Workshop estimate snapshot with submit/approve/reject and QWeb report. |
| Billing / invoice conversion | DEFER_WITH_CONTRACT | Odoo Accounting/future finance owner; Workshop does not create a second invoice engine. |
| Purchasing integration | REUSE_OWNER | Existing Purchase/Inventory contracts are consumed indirectly; no Workshop PO authority. |
| Vehicle smart integration | KEEP_AND_HARDEN | Unit Workshop counters/history action. |
| Mechanic / HR integration | MERGE_WITHOUT_LOSS | Canonical `fleetone.driver` mechanic flag, employee link and RO billing rate reused; Workshop adds skills and assignment metrics only. |
| Odoo Maintenance bridge deferred by Vehicle | MOVE_TO_NAMED_OWNER | Implemented here with all 6 Equipment fields/6 methods and 4 Request fields/5 methods preserved; extra Repair/Workshop links are additive. |
| Maintenance History | DEFER_WITH_CONTRACT | Addon #24 consumes Repair + Workshop evidence; #23 has no forward dependency. |
| Workshop tags / recall / campaign | DEFER_WITH_CONTRACT | Recall remains #25; PM/Tickler/Repair retain their owners. Workshop does not pre-own campaign semantics. |
| Portal/dashboard custom controllers | REJECT_WITH_REASON | Original files are only commented tutorial/design intent; no insecure or speculative public endpoint is invented. |
| PDF Work Order / Job Card / Estimate / Goods Issue evidence | KEEP_AND_HARDEN | Four QWeb reports provide Workshop Order, Job Card, Estimate and Part Request/GIN preparation evidence. |
| Historical ACL XML ID `access_fleetone_workshop_fleetone_workshop` | KEEP_AND_HARDEN | Preserved on the real Workshop Order model for Workshop Planner, with delete denied; broad `base.group_user` full CRUD is removed. |
| Generic tutorial model / views / demo | REJECT_WITH_REASON | No real business ORM existed; replaced by enterprise models and operational UI without retaining fake tutorial authority. |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` means source/design intent is accounted for. It does **not** mean the Windows Odoo runtime has already passed.

