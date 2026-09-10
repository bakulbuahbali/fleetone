# Security Matrix
Viewer reads AI evidence; Operator builds features/scores/forecasts/reviews; Model Manager manages model profiles/calibration; Manager includes all; Auditor reads immutable evidence. Predecessor records remain protected by predecessor ACL/rules and are never mutated by AI.


Odoo 19 privilege hierarchy: the AI application category is linked to `res.groups.privilege`; Viewer/Operator/Model Manager/Manager/Auditor groups use `privilege_id`. Direct `category_id` on `res.groups` is forbidden.
