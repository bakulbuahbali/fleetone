# FleetOne Maintenance Recall Security

This addon reuses the canonical Recall roles. Recall Viewer reads Workbench and Review Checkpoints; Recall User may run the governed Review & Snapshot wizard. Checkpoints are immutable and can only be created through a non-serializable internal context token after backend Recall User authorization. Allowed-company record rules apply to checkpoint evidence.

Cross-domain counts use bounded technical reads to freeze aggregate review evidence. Drill-down actions do not sudo and therefore never grant Workshop, Alerts, Integration or AI access that the user does not already possess. UI visibility is not authorization.
