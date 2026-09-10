# Predecessor / Cross-domain Integration Matrix

| Owner | Contract consumed | Maintenance Recall usage |
|---|---|---|
| `fleetone_recall` | Campaign state/progress, Unit lines, RO/Tickler/History counts, `action_sync_progress()` | canonical lifecycle and progress source |
| `fleetone_repair` | `recall_campaign_id` on Repair Orders | derive Recall repair IDs |
| `fleetone_workshop` | `fleetone.workshop.order.repair_order_id` | execution visibility and open-work count |
| `fleetone_maintenance_history` | Recall provenance already owned by Recall/History | checkpoint History count, canonical navigation retained |
| `fleetone_alerts` | `fleetone.alert.event.source_model/source_res_id`, Recall adapter | Recall attention visibility |
| `fleetone_ai_predictive` | active Prediction by `vehicle_id`, `risk_band` | critical Unit risk visibility |
| `fleetone_integration` | Integration Event source provenance | integration evidence visibility |

No predecessor source file is modified.
