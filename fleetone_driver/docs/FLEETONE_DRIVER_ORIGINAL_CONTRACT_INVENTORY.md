

# FleetOne Driver — Original Contract Inventory

- Original active files (basename not starting `0`): **26**
- Original model / extension identities: **15**
- Original legacy `_sql_constraints` declarations: **4**
- Original active XML IDs parsed: **0**
- Original ACL CSV IDs: **1**

The snapshot used by deterministic validation is `scripts/original_contract_snapshot.json`.

## `fleet.vehicle`
- Files: `models/fleet_vehicle_inherit.py`
- Fields (5): `fleetone_assignment_count`, `fleetone_driver_active`, `fleetone_driver_code`, `fleetone_driver_id`, `fleetone_driver_partner_id`
- Methods (9): `_compute_fleetone_assignment_stats`, `_compute_fleetone_driver_id`, `_compute_fleetone_driver_partner_id`, `_fleetone_create_assignment_history`, `_fleetone_resolve_partner_from_driver`, `_inverse_fleetone_driver_id`, `_onchange_driver_id_sync_fleetone_driver`, `action_open_driver_assignments`, `action_open_fleetone_driver`

## `fleetone.driver`
- Files: `models/driver_driver.py`
- Fields (17): `active`, `code`, `company_id`, `date_hired`, `date_terminated`, `emergency_contact_name`, `emergency_contact_phone`, `employee_id`, `employee_number`, `is_driver`, `is_mechanic`, `name`, `note`, `partner_id`, `ro_billing_rate`, `vehicle_count`, `vehicle_ids`
- Methods (8): `_check_employment_dates`, `_check_ro_billing_rate`, `_compute_vehicle_stats`, `_make_unique_code`, `_sanitize_code`, `action_open_vehicles`, `create`, `write`

## `fleetone.driver.assignment`
- Files: `models/driver_assignment.py`
- Fields (15): `active`, `company_id`, `driver_id`, `employee_id`, `is_current`, `name`, `notes`, `start_datetime`, `start_hour_meter`, `start_odometer`, `state`, `stop_datetime`, `stop_hour_meter`, `stop_odometer`, `vehicle_id`
- Methods (9): `_auto_close_previous_open_assignments`, `_check_dates`, `_check_overlaps`, `_compute_is_current`, `_compute_state`, `action_close`, `action_reopen`, `create`, `write`

## `fleetone.driver.document`
- Files: `models/driver_document.py`
- Fields (17): `active`, `attachment_ids`, `company_id`, `days_to_expire`, `display_name`, `document_number`, `driver_id`, `employee_id`, `expiry_date`, `is_expired`, `issue_date`, `issuing_authority`, `notes`, `reminder_date`, `reminder_days`, `state`, `type_id`
- Methods (12): `_check_dates`, `_check_type_requirements`, `_compute_days_to_expire`, `_compute_display_name`, `_compute_is_expired`, `_compute_reminder_date`, `_onchange_type_id`, `_prepare_expiry_alert_payload`, `action_cancel`, `action_set_draft`, `action_set_expired`, `action_set_valid`

## `fleetone.driver.document.type`
- Files: `models/driver_document.py`
- Fields (8): `active`, `code`, `default_reminder_days`, `name`, `note`, `require_expiry`, `require_number`, `sequence`
- Methods (0): _none_

## `fleetone.driver.license`
- Files: `models/driver_license.py`
- Fields (17): `active`, `company_id`, `country_id`, `days_to_expire`, `display_name`, `driver_id`, `expiry_date`, `is_certification`, `is_due_soon`, `is_expired`, `issue_date`, `issuing_authority`, `license_number`, `license_type_id`, `name`, `notes`, `state`
- Methods (6): `_check_dates`, `_check_license_number`, `_compute_display_name`, `_compute_expiration_status`, `_domain_expiring_within`, `_onchange_issue_date`

## `fleetone.driver.medical`
- Files: `models/driver_medical.py`
- Fields (17): `active`, `attachment_id`, `company_id`, `display_name`, `documents_document_id`, `driver_id`, `expiring_threshold_days`, `expiry_date`, `expiry_days`, `issue_date`, `issuing_partner_id`, `medical_kind`, `notes`, `reference`, `result_state`, `title`, `validity_state`
- Methods (5): `_check_dates`, `_compute_display_name`, `_compute_expiry`, `action_open_primary_attachment`, `name_get`

## `fleetone.driver.rule.helper`
- Files: `models/driver_rule_helper.py`
- Fields (0): _none_
- Methods (39): `_ft_rule_get_company`, `_ft_rule_get_company_ids`, `_ft_rule_get_department`, `_ft_rule_get_driver`, `_ft_rule_get_employee`, `_ft_rule_get_main_company_id`, `_ft_rule_get_manager_employee`, `_ft_rule_get_user`, `apply_domain_to_action`, `domain_child_model_by_company`, `domain_child_model_by_driver`, `domain_child_model_by_driver_manager`, `domain_company`, `domain_department_self`, `domain_driver_self`, `domain_employee_department`, `domain_employee_manager_scope`, `domain_employee_self`, `domain_fleetone_driver_company`, `domain_fleetone_driver_compliance`, `domain_fleetone_driver_department`, `domain_fleetone_driver_manager`, `domain_fleetone_driver_self`, `domain_main_company`, `domain_none`, `explain_current_access_context`, `get_child_driver_domain`, `get_driver_assignment_domain`, `get_driver_document_domain`, `get_driver_license_domain`, `get_driver_medical_domain`, `get_driver_time_domain`, `get_driver_training_domain`, `get_driver_violation_domain`, `get_fleetone_driver_domain`, `is_compliance_officer`, `is_driver_manager`, `is_driver_user`, `is_system_user`

## `fleetone.driver.time`
- Files: `models/driver_time.py`
- Fields (15): `active`, `company_id`, `date`, `description`, `display_name`, `driver_id`, `duration_mode`, `employee_id`, `end_datetime`, `hours`, `name`, `notes`, `start_datetime`, `state`, `time_type`
- Methods (12): `_check_company_consistency`, `_check_hours_and_range`, `_compute_display_name`, `_onchange_driver_set_employee`, `_onchange_duration_mode`, `_onchange_range_compute_hours`, `action_approve`, `action_cancel`, `action_confirm`, `action_reset_to_draft`, `create`, `write`

## `fleetone.driver.training`
- Files: `models/driver_training.py`
- Fields (17): `attachment_ids`, `company_id`, `cost`, `currency_id`, `date`, `driver_id`, `duration_hours`, `is_expired`, `location`, `name`, `notes`, `provider`, `reference`, `state`, `time_id`, `training_type`, `valid_until`
- Methods (14): `_compute_is_expired`, `_compute_name`, `_constrains_cost`, `_constrains_duration_hours`, `_constrains_valid_until`, `_prepare_time_tracker_vals`, `_sync_time_tracker_create_or_update`, `_time_tracker_model_loaded`, `action_cancel`, `action_done`, `action_reset_to_draft`, `create`, `unlink`, `write`

## `fleetone.driver.violation`
- Files: `models/driver_violation.py`
- Fields (11): `active`, `company_id`, `currency_id`, `driver_id`, `line_ids`, `name`, `notes`, `state`, `total_cost`, `vehicle_id`, `violation_date`
- Methods (8): `_compute_total_cost`, `_onchange_driver_id`, `action_cancel`, `action_close`, `action_confirm`, `action_mark_paid`, `action_reset_to_draft`, `create`

## `fleetone.driver.violation.line`
- Files: `models/driver_violation.py`
- Fields (10): `active`, `company_id`, `cost`, `currency_id`, `driver_id`, `is_paid`, `is_payroll_deduct`, `note`, `violation_code_id`, `violation_id`
- Methods (2): `_check_company_consistency`, `_check_cost`

## `fleetone.mail.thread.mixin`
- Files: `models/mail_thread_mixin.py`
- Fields (0): _none_
- Methods (35): `_ft_mail_build_change_message`, `_ft_mail_build_escalation_message`, `_ft_mail_build_internal_message`, `_ft_mail_build_record_snapshot_lines`, `_ft_mail_collect_candidate_partners`, `_ft_mail_default_relation_field_names`, `_ft_mail_driver_field_names`, `_ft_mail_employee_field_names`, `_ft_mail_empty_partner`, `_ft_mail_escalate_date_field`, `_ft_mail_extract_partner_from_value`, `_ft_mail_extract_user_from_value`, `_ft_mail_get_candidate_partners`, `_ft_mail_get_default_activity_type`, `_ft_mail_get_primary_user`, `_ft_mail_handle_create_followers`, `_ft_mail_handle_date_escalation`, `_ft_mail_handle_state_change_message`, `_ft_mail_handle_write_followers`, `_ft_mail_has_activity_schedule`, `_ft_mail_has_message_post`, `_ft_mail_has_message_subscribe`, `_ft_mail_is_due_within_days`, `_ft_mail_is_overdue`, `_ft_mail_partner_field_names`, `_ft_mail_post_message_safe`, `_ft_mail_resolve_partner_from_driver`, `_ft_mail_resolve_partner_from_employee`, `_ft_mail_resolve_partner_from_user`, `_ft_mail_schedule_activity_safe`, `_ft_mail_should_handle_followers`, `_ft_mail_subscribe_default_followers`, `_ft_mail_subscribe_partners_safe`, `_ft_mail_user_field_names`, `_ft_mail_watched_relation_fields`

## `hr.employee`
- Files: `models/hr_employee_inherit.py`
- Fields (11): `fleetone_date_hired`, `fleetone_date_terminated`, `fleetone_driver_id`, `fleetone_emergency_contact_name`, `fleetone_emergency_contact_phone`, `fleetone_emergency_contact_relation`, `fleetone_employee_no`, `fleetone_is_driver`, `fleetone_is_mechanic`, `fleetone_notes`, `fleetone_ro_billing_rate`
- Methods (8): `_check_driver_profile_link`, `_check_mechanic_rate`, `_fleetone_ensure_driver_profile`, `_fleetone_get_best_partner`, `_fleetone_prepare_driver_vals`, `_fleetone_sync_driver_profile`, `create`, `write`

## `res.partner`
- Files: `models/res_partner_inherit.py`
- Fields (4): `fleetone_driver_active`, `fleetone_driver_code`, `fleetone_driver_id`, `is_fleetone_driver`
- Methods (8): `_compute_fleetone_driver_id`, `_fleetone_archive_driver_record`, `_fleetone_create_driver_record`, `_fleetone_unarchive_driver_record`, `_inverse_fleetone_driver_id`, `action_open_fleetone_driver`, `create`, `write`

## Original ACL ID

`access_fleetone_driver_fleetone_driver` is preserved as a compatibility XML/CSV ID but is repointed from the broken scaffold target to the real `model_fleetone_driver` with read-only Driver User rights.

## Backup exclusion

Files such as `00_driver_driver.py`, `00_driver_violation.py`, and every other basename beginning with `0` are intentionally absent from this inventory and package.



