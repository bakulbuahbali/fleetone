# Source Reconciliation
The active #40 baseline is tutorial scaffold plus a meaningful Tracker Unit AI bridge. The active target-structure document describes intended feature/model/training/scoring/prediction/forecast/monitoring/explanation layers. Digit-prefixed files are excluded. The rebuild preserves the bridge exactly, removes fake tutorial functionality, implements a transparent Odoo-native predictive baseline, and consumes published predecessor AI handoffs without moving ownership.


## Runtime repair 19.0.2.0.1

The 2026-08-28 Windows Odoo 19 activation traceback proved that `res.groups.category_id` is no longer valid. The security hierarchy now follows Odoo 19 exactly: `ir.module.category` → `res.groups.privilege.category_id` → `res.groups.privilege_id`. No business model or predecessor ownership changed.


## Runtime repair 19.0.2.0.2

The 2026-08-28 Windows Odoo activation traceback proved that `view_ai_explanation_search` referenced `name`, while `fleetone.ai.explanation` does not define that field. The Search View now uses `feature_label`. The deterministic validator now checks every owned/transient view field, inline relation field, object-button method, Search domain field, and group-by field against the local model contract before runtime.
