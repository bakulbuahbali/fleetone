# FleetOne Documents — Driver #7 Handoff Matrix

Driver #7 explicitly deferred `fleetone.driver.document.type` and `fleetone.driver.document` to addon #10.

## Document Type compatibility

All original handed-off fields are represented: `active`, `code`, `default_reminder_days`, `name`, `note`, `require_expiry`, `require_number`, `sequence`.

The compatibility model is a read-only SQL projection of `fleetone.document.type`, with an additional company/canonical link for safe multi-company navigation.

## Driver Document compatibility

All original handed-off fields are represented: `active`, `attachment_ids`, `company_id`, `days_to_expire`, `display_name`, `document_number`, `driver_id`, `employee_id`, `expiry_date`, `is_expired`, `issue_date`, `issuing_authority`, `notes`, `reminder_date`, `reminder_days`, `state`, `type_id`.

All original handed-off method names are preserved:
`_check_dates`, `_check_type_requirements`, `_compute_days_to_expire`, `_compute_display_name`, `_compute_is_expired`, `_compute_reminder_date`, `_onchange_type_id`, `_prepare_expiry_alert_payload`, `action_cancel`, `action_set_draft`, `action_set_expired`, `action_set_valid`.

Actions delegate to the canonical `fleetone.document` workflow. Create/write/unlink on compatibility rows are forbidden, preventing parallel source-of-truth behavior.

