# FleetOne Documents — Full Structural Inventory

- Original active files (basename not starting `0`): **24**
- Corrected source files at inventory time: **83**
- Original model/extension identities: **10**
- Corrected model/extension/transient identities: **26**
- Original `models.Constraint`: **7**
- Legacy `_sql_constraints` allowed in corrected package: **0**

## Corrected model inventory

### `fleet.vehicle`
- Original #10 identity: YES
- Files: `models/fleet_vehicle_inherit.py`
- Fields (9): `fleetone_document_active_count`, `fleetone_document_count`, `fleetone_document_expired_count`, `fleetone_document_expiring_count`, `fleetone_document_has_issues`, `fleetone_document_ids`, `fleetone_document_last_expiry_date`, `fleetone_document_last_review_date`, `fleetone_document_non_compliant_count`
- Methods (15): `_compute_fleetone_document_statistics`, `_fleetone_get_document_action_domain`, `_fleetone_get_document_default_confidentiality`, `_fleetone_get_document_default_responsible`, `_fleetone_get_document_default_scope`, `_fleetone_get_document_issue_domain`, `_fleetone_get_document_summary`, `_fleetone_prepare_document_context`, `action_create_fleetone_document`, `action_open_fleetone_documents_dashboard`, `action_view_fleetone_document_issues`, `action_view_fleetone_documents`, `action_view_fleetone_expired_documents`, `action_view_fleetone_expiring_documents`, `action_view_fleetone_non_compliant_documents`

### `fleetone.component.registry`
- Original #10 identity: NO / integration or handoff
- Files: `models/component_inherit.py`
- Fields (3): `document_count`, `document_ids`, `document_issue_count`
- Methods (3): `_compute_document_summary`, `action_create_document`, `action_view_documents`

### `fleetone.document`
- Original #10 identity: YES
- Files: `models/document.py`, `models/document_enterprise.py`
- Fields (38): `attachment_count`, `compliance_state`, `component_id`, `confidentiality`, `document_scope`, `driver_certification_id`, `driver_id`, `driver_license_id`, `driver_medical_id`, `driver_profile_id`, `driver_training_id`, `full_reference`, `has_attachments`, `is_compliant`, `is_confidential`, `is_latest_version`, `is_mandatory`, `issue_date`, `latest_attachment_id`, `latest_file_name`, `latest_line_id`, `line_count`, `line_ids`, `needs_attention`, `note`, `owner_department_id`, `permit_id`, `priority`, `received_date`, `responsible_id`, `review_date`, `stock_picking_id`, `target_display_name`, `target_kind`, `unit_license_id`, `vehicle_id`, `vehicle_license_id`, `version`
- Methods (52): `_call_lifecycle_super`, `_check_doc_type_requirements`, `_check_enterprise_scope_target`, `_check_predecessor_company_consistency`, `_check_related_company_consistency`, `_check_scope_relations`, `_compute_compliance_status`, `_compute_full_reference`, `_compute_has_attachments`, `_compute_latest_line`, `_compute_line_statistics`, `_compute_needs_attention`, `_compute_target_descriptor`, `_cron_refresh_document_status`, `_fleetone_check_confidential_access`, `_fleetone_is_document_officer`, `_fleetone_require_document_manager`, `_fleetone_require_document_officer`, `_get_related_summary`, `_onchange_doc_type_id`, `_onchange_driver_id`, `_onchange_is_confidential`, `_onchange_stock_picking_id`, `_onchange_vehicle_id`, `_prepare_create_vals`, `_prepare_document_line_vals`, `_prepare_predecessor_links`, `action_archive_document`, `action_cancel_document`, `action_confirm_document`, `action_download_latest_attachment`, `action_mark_expired`, `action_open_latest_attachment`, `action_open_link_existing_wizard`, `action_open_reassign_wizard`, `action_open_upload_wizard`, `action_reactivate_document`, `action_refresh_compliance`, `action_schedule_expiry_activity`, `action_set_latest_version`, `action_unset_latest_version`, `action_view_document_lines`, `action_view_driver`, `action_view_driver_profile`, `action_view_partner`, `action_view_stock_picking`, `action_view_vehicle`, `copy`, `create`, `name_search`, `unlink`, `write`

### `fleetone.document.line`
- Original #10 identity: YES
- Files: `models/document_enterprise.py`, `models/document_line.py`
- Fields (33): `active`, `attachment_id`, `checksum`, `company_id`, `days_to_expire`, `description`, `display_name`, `doc_type_id`, `document_id`, `document_name`, `document_no`, `driver_id`, `effective_date`, `expiry_date`, `expiry_status`, `file_name`, `file_size`, `has_attachment`, `is_current`, `is_expired`, `line_type`, `mimetype`, `name`, `note`, `partner_id`, `sequence`, `source`, `state`, `uploaded_by`, `uploaded_on`, `vehicle_id`, `version_label`, `version_no`
- Methods (33): `_build_version_label`, `_check_attachment_required`, `_check_company_consistency`, `_check_effective_expiry_date`, `_check_sequence`, `_check_single_current_version`, `_check_version_no`, `_compute_attachment_info`, `_compute_display_name`, `_compute_has_attachment`, `_compute_line_expiry`, `_default_company_id`, `_default_effective_date`, `_default_sequence`, `_default_version_no`, `_fleetone_check_attachment_access`, `_get_line_summary`, `_onchange_attachment_id`, `_onchange_version_no`, `_prepare_attachment_values`, `_prepare_create_vals`, `action_activate_line`, `action_archive_line`, `action_download_attachment`, `action_open_attachment`, `action_set_as_current`, `action_view_attachment_record`, `copy`, `create`, `name_get`, `name_search`, `unlink`, `write`

### `fleetone.document.link.wizard`
- Original #10 identity: NO / integration or handoff
- Files: `wizards/document_link_wizard.py`
- Fields (5): `attachment_ids`, `document_id`, `effective_date`, `mark_last_as_current`, `note`
- Methods (1): `action_link`

### `fleetone.document.mixin`
- Original #10 identity: YES
- Files: `models/document_mixin.py`
- Fields (20): `active`, `can_expire`, `company_id`, `date_document`, `days_to_expire`, `description`, `doc_no`, `doc_type_id`, `expiry_status`, `is_expired`, `is_expiring_soon`, `issuer`, `name`, `partner_id`, `reference`, `reminder_days`, `state`, `tag_ids`, `valid_from`, `valid_to`
- Methods (30): `_check_reminder_days`, `_check_state_active_consistency`, `_check_validity_range`, `_compute_can_expire`, `_compute_expiry_info`, `_default_company_id`, `_default_date_document`, `_default_doc_no`, `_default_reminder_days`, `_generate_doc_no`, `_get_doc_no_sequence_code`, `_get_expiry_bucket`, `_is_due_for_reminder`, `_onchange_state`, `_onchange_valid_to`, `_prepare_create_vals`, `_prepare_expiry_activity_note`, `_prepare_expiry_activity_summary`, `_python_today`, `_today`, `action_archive_document`, `action_cancel_document`, `action_reactivate_document`, `action_set_active`, `action_set_draft`, `action_set_expired`, `create`, `name_get`, `name_search`, `write`

### `fleetone.document.reassign.wizard`
- Original #10 identity: NO / integration or handoff
- Files: `wizards/document_reassign_wizard.py`
- Fields (15): `component_id`, `document_id`, `driver_certification_id`, `driver_license_id`, `driver_medical_id`, `driver_profile_id`, `driver_training_id`, `partner_id`, `permit_id`, `reason`, `stock_picking_id`, `target_kind`, `unit_license_id`, `vehicle_id`, `vehicle_license_id`
- Methods (3): `_require_manager`, `_target_values`, `action_reassign`

### `fleetone.document.tag`
- Original #10 identity: YES
- Files: `models/document_tag.py`
- Fields (17): `active`, `active_document_count`, `category`, `code`, `color`, `company_id`, `description`, `display_name`, `document_count`, `expired_document_count`, `is_confidential`, `is_expiry_related`, `is_system`, `name`, `note`, `sequence`, `tag_scope`
- Methods (24): `_check_code`, `_check_name_not_empty`, `_check_sequence`, `_compute_display_name`, `_compute_document_count`, `_default_color`, `_default_company_id`, `_default_sequence`, `_generate_code`, `_get_usage_summary`, `_onchange_category`, `_onchange_name`, `_prepare_copy_vals`, `_prepare_create_vals`, `_sanitize_code`, `action_activate_tag`, `action_archive_tag`, `action_view_documents`, `copy`, `create`, `name_get`, `name_search`, `unlink`, `write`

### `fleetone.document.type`
- Original #10 identity: YES
- Files: `models/document_type.py`
- Fields (25): `active`, `active_document_count`, `allow_multiple_versions`, `applies_to`, `auto_activate_on_create`, `category`, `code`, `color`, `company_id`, `default_reminder_days`, `default_tag_ids`, `description`, `display_name`, `document_count`, `expired_document_count`, `expiring_document_count`, `is_confidential`, `is_system`, `name`, `note`, `requires_attachment`, `requires_expiry`, `requires_partner`, `requires_reference`, `sequence`
- Methods (27): `_check_code`, `_check_default_reminder_days`, `_check_expiry_settings`, `_check_name_not_empty`, `_check_sequence`, `_compute_display_name`, `_compute_document_count`, `_default_company_id`, `_default_reminder_days`, `_default_sequence`, `_generate_code`, `_get_usage_summary`, `_onchange_category`, `_onchange_name`, `_onchange_requires_expiry`, `_prepare_create_vals`, `_prepare_document_defaults`, `_sanitize_code`, `action_activate_type`, `action_archive_type`, `action_view_documents`, `copy`, `create`, `name_get`, `name_search`, `unlink`, `write`

### `fleetone.document.upload.wizard`
- Original #10 identity: NO / integration or handoff
- Files: `wizards/document_upload_wizard.py`
- Fields (6): `attachment_ids`, `document_id`, `effective_date`, `line_type`, `mark_last_as_current`, `note`
- Methods (2): `_require_document_user`, `action_upload`

### `fleetone.driver`
- Original #10 identity: NO / integration or handoff
- Files: `models/fleetone_driver_inherit.py`
- Fields (4): `document_count`, `document_ids`, `document_issue_count`, `nearest_document_expiry`
- Methods (4): `_compute_document_summary`, `action_create_document`, `action_view_document_issues`, `action_view_documents`

### `fleetone.driver.certification`
- Original #10 identity: NO / integration or handoff
- Files: `models/license_cert_inherit.py`
- Fields (2): `fleetone_document_count`, `fleetone_document_ids`
- Methods (3): `_compute_fleetone_document_count`, `action_create_fleetone_document`, `action_view_fleetone_documents`

### `fleetone.driver.document`
- Original #10 identity: NO / integration or handoff
- Files: `models/driver_document_compat.py`
- Fields (18): `active`, `attachment_ids`, `canonical_document_id`, `company_id`, `days_to_expire`, `display_name`, `document_number`, `driver_id`, `employee_id`, `expiry_date`, `is_expired`, `issue_date`, `issuing_authority`, `notes`, `reminder_date`, `reminder_days`, `state`, `type_id`
- Methods (19): `_canonical`, `_check_dates`, `_check_type_requirements`, `_compute_attachment_ids`, `_compute_days_to_expire`, `_compute_display_name`, `_compute_is_expired`, `_compute_reminder_date`, `_onchange_type_id`, `_prepare_expiry_alert_payload`, `action_cancel`, `action_open_canonical_document`, `action_set_draft`, `action_set_expired`, `action_set_valid`, `create`, `init`, `unlink`, `write`

### `fleetone.driver.document.type`
- Original #10 identity: NO / integration or handoff
- Files: `models/driver_document_compat.py`
- Fields (10): `active`, `canonical_type_id`, `code`, `company_id`, `default_reminder_days`, `name`, `note`, `require_expiry`, `require_number`, `sequence`
- Methods (5): `action_open_canonical_type`, `create`, `init`, `unlink`, `write`

### `fleetone.driver.license`
- Original #10 identity: NO / integration or handoff
- Files: `models/license_cert_inherit.py`
- Fields (2): `fleetone_document_count`, `fleetone_document_ids`
- Methods (3): `_compute_fleetone_document_count`, `action_create_fleetone_document`, `action_view_fleetone_documents`

### `fleetone.driver.medical`
- Original #10 identity: NO / integration or handoff
- Files: `models/license_cert_inherit.py`
- Fields (3): `documents_document_ref_id`, `fleetone_document_count`, `fleetone_document_ids`
- Methods (5): `_compute_documents_document_ref_id`, `_compute_fleetone_document_count`, `_inverse_documents_document_ref_id`, `action_create_fleetone_document`, `action_view_fleetone_documents`

### `fleetone.driver.training`
- Original #10 identity: NO / integration or handoff
- Files: `models/license_cert_inherit.py`
- Fields (2): `fleetone_document_count`, `fleetone_document_ids`
- Methods (3): `_compute_fleetone_document_count`, `action_create_fleetone_document`, `action_view_fleetone_documents`

### `fleetone.permit`
- Original #10 identity: NO / integration or handoff
- Files: `models/license_inherit.py`
- Fields (2): `fleetone_document_count`, `fleetone_document_ids`
- Methods (3): `_compute_fleetone_document_count`, `action_create_fleetone_document`, `action_view_fleetone_documents`

### `fleetone.unit.license`
- Original #10 identity: NO / integration or handoff
- Files: `models/license_inherit.py`
- Fields (2): `fleetone_document_count`, `fleetone_document_ids`
- Methods (3): `_compute_fleetone_document_count`, `action_create_fleetone_document`, `action_view_fleetone_documents`

### `fleetone.vehicle.license`
- Original #10 identity: NO / integration or handoff
- Files: `models/license_inherit.py`
- Fields (2): `fleetone_document_count`, `fleetone_document_ids`
- Methods (3): `_compute_fleetone_document_count`, `action_create_fleetone_document`, `action_view_fleetone_documents`

### `hr.employee`
- Original #10 identity: YES
- Files: `models/hr_employee_inherit.py`
- Fields (10): `fleetone_document_active_count`, `fleetone_document_count`, `fleetone_document_expired_count`, `fleetone_document_expiring_count`, `fleetone_document_has_issues`, `fleetone_document_ids`, `fleetone_document_last_expiry_date`, `fleetone_document_last_review_date`, `fleetone_document_non_compliant_count`, `fleetone_document_required_missing`
- Methods (16): `_compute_fleetone_document_statistics`, `_fleetone_get_document_action_domain`, `_fleetone_get_document_default_confidentiality`, `_fleetone_get_document_default_partner`, `_fleetone_get_document_default_responsible`, `_fleetone_get_document_default_scope`, `_fleetone_get_document_issue_domain`, `_fleetone_get_document_summary`, `_fleetone_prepare_document_context`, `action_create_fleetone_document`, `action_open_fleetone_documents_dashboard`, `action_view_fleetone_document_issues`, `action_view_fleetone_documents`, `action_view_fleetone_expired_documents`, `action_view_fleetone_expiring_documents`, `action_view_fleetone_non_compliant_documents`

### `mail.activity`
- Original #10 identity: YES
- Files: `models/mail_activity_inherit.py`
- Fields (13): `fleetone_activity_bucket`, `fleetone_document_company_id`, `fleetone_document_compliance_state`, `fleetone_document_days_to_expire`, `fleetone_document_expiry_status`, `fleetone_document_id`, `fleetone_document_responsible_id`, `fleetone_document_scope`, `fleetone_document_state`, `fleetone_document_valid_to`, `fleetone_escalation_user_id`, `fleetone_is_document_activity`, `fleetone_needs_escalation`
- Methods (20): `_check_fleetone_document_activity_integrity`, `_compute_fleetone_activity_bucket`, `_compute_fleetone_document_activity_fields`, `_compute_fleetone_escalation_user_id`, `_compute_fleetone_needs_escalation`, `_fleetone_build_activity_note`, `_fleetone_build_activity_summary`, `_fleetone_ensure_escalation_activity`, `_fleetone_get_company_activity_type`, `_fleetone_get_preferred_activity_user`, `_fleetone_get_preferred_deadline`, `_fleetone_postprocess_document_activities_on_create`, `_fleetone_postprocess_document_activities_on_write`, `_fleetone_schedule_missing_document_activities`, `_fleetone_sync_activity_from_document_policy`, `_fleetone_sync_company_document_activities`, `action_fleetone_open_document`, `action_fleetone_schedule_escalation_now`, `create`, `write`

### `res.company`
- Original #10 identity: YES
- Files: `models/res_company_inherit.py`
- Fields (35): `fleetone_document_activity_type_id`, `fleetone_document_allow_delete_archived`, `fleetone_document_allow_multiple_versions`, `fleetone_document_archive_only_if_attachment_exists`, `fleetone_document_auto_archive_cancelled`, `fleetone_document_auto_archive_expired`, `fleetone_document_auto_fill_review_date`, `fleetone_document_auto_schedule_activity`, `fleetone_document_count`, `fleetone_document_critical_days`, `fleetone_document_default_confidentiality`, `fleetone_document_default_is_confidential`, `fleetone_document_default_is_mandatory`, `fleetone_document_default_owner_user_id`, `fleetone_document_default_priority`, `fleetone_document_default_reminder_days`, `fleetone_document_default_scope`, `fleetone_document_enabled`, `fleetone_document_escalate_critical`, `fleetone_document_expired_count`, `fleetone_document_expiring_count`, `fleetone_document_force_attachment`, `fleetone_document_force_responsible_user`, `fleetone_document_keep_latest_version_only`, `fleetone_document_manager_user_id`, `fleetone_document_max_file_size_mb`, `fleetone_document_non_compliant_count`, `fleetone_document_notify_before_review`, `fleetone_document_notify_manager`, `fleetone_document_notify_responsible_user`, `fleetone_document_restrict_confidential_download`, `fleetone_document_retention_days`, `fleetone_document_review_cycle_days`, `fleetone_document_review_notice_days`, `fleetone_document_warning_days`
- Methods (15): `_check_fleetone_document_activity_type`, `_check_fleetone_document_manager`, `_check_fleetone_document_positive_numbers`, `_check_fleetone_document_reminder_hierarchy`, `_compute_fleetone_document_statistics`, `_get_fleetone_document_defaults`, `_get_fleetone_document_policy_summary`, `_onchange_fleetone_document_auto_schedule_activity`, `_onchange_fleetone_document_default_confidentiality`, `_onchange_fleetone_document_default_is_confidential`, `_onchange_fleetone_document_default_reminder_days`, `_onchange_fleetone_document_warning_days`, `action_view_expired_fleetone_documents`, `action_view_fleetone_documents`, `action_view_non_compliant_fleetone_documents`

### `res.config.settings`
- Original #10 identity: NO / integration or handoff
- Files: `models/res_config_settings.py`
- Fields (27): `fleetone_document_activity_type_id`, `fleetone_document_allow_delete_archived`, `fleetone_document_archive_only_if_attachment_exists`, `fleetone_document_auto_archive_cancelled`, `fleetone_document_auto_archive_expired`, `fleetone_document_auto_schedule_activity`, `fleetone_document_critical_days`, `fleetone_document_default_confidentiality`, `fleetone_document_default_is_mandatory`, `fleetone_document_default_owner_user_id`, `fleetone_document_default_priority`, `fleetone_document_default_reminder_days`, `fleetone_document_default_scope`, `fleetone_document_enabled`, `fleetone_document_escalate_critical`, `fleetone_document_force_attachment`, `fleetone_document_force_responsible_user`, `fleetone_document_keep_latest_version_only`, `fleetone_document_manager_user_id`, `fleetone_document_max_file_size_mb`, `fleetone_document_notify_manager`, `fleetone_document_notify_responsible_user`, `fleetone_document_restrict_confidential_download`, `fleetone_document_retention_days`, `fleetone_document_review_cycle_days`, `fleetone_document_review_notice_days`, `fleetone_document_warning_days`
- Methods (0): _none declared in #10_

### `res.partner`
- Original #10 identity: NO / integration or handoff
- Files: `models/res_partner_inherit.py`
- Fields (3): `fleetone_document_count`, `fleetone_document_ids`, `fleetone_document_issue_count`
- Methods (2): `_compute_fleetone_document_summary`, `action_view_fleetone_documents`

### `stock.picking`
- Original #10 identity: YES
- Files: `models/stock_picking_inherit.py`
- Fields (9): `fleetone_document_active_count`, `fleetone_document_count`, `fleetone_document_expired_count`, `fleetone_document_expiring_count`, `fleetone_document_has_issues`, `fleetone_document_ids`, `fleetone_document_last_expiry_date`, `fleetone_document_last_review_date`, `fleetone_document_non_compliant_count`
- Methods (18): `_compute_fleetone_document_statistics`, `_fleetone_get_document_action_domain`, `_fleetone_get_document_default_company`, `_fleetone_get_document_default_partner`, `_fleetone_get_document_default_responsible`, `_fleetone_get_document_default_scope`, `_fleetone_get_document_default_vehicle`, `_fleetone_get_document_issue_domain`, `_fleetone_get_document_reference`, `_fleetone_get_document_summary`, `_fleetone_prepare_document_context`, `action_create_fleetone_document`, `action_open_fleetone_documents_dashboard`, `action_view_fleetone_document_issues`, `action_view_fleetone_documents`, `action_view_fleetone_expired_documents`, `action_view_fleetone_expiring_documents`, `action_view_fleetone_non_compliant_documents`

## Preservation comparison

- Missing original model identities: **0** (enforced by validator)
- Missing original fields: **0** (enforced by validator)
- Missing original methods: **0** (enforced by validator)
- Driver #7 handed-off model identities missing: **0** (enforced by validator)

The inventory describes source structure only. Runtime model registration remains a separate Windows Odoo acceptance gate.

## Final corrected source count

The source/static-ready corrected addon contains **85 files**. Digit-prefixed backup/history files, `.ssh` repair artifacts, bytecode and `__pycache__` are excluded from production packaging. Runtime acceptance remains separate.

