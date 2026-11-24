

# FleetOne Driver — Full Structural Inventory

- Original active files: **26**
- Corrected candidate files at final inventory: **47**
- Original model / extension identities: **15**
- Corrected loaded model / extension identities: **8**
- Original legacy `_sql_constraints`: **4**
- Corrected legacy `_sql_constraints`: **0**

## Loaded corrected identities

### `fleet.vehicle`
- Files: `models/fleet_vehicle_inherit.py`
- Fields (5): `fleetone_assignment_count`, `fleetone_driver_active`, `fleetone_driver_code`, `fleetone_driver_id`, `fleetone_driver_partner_id`
- Methods (10): `_assignment_model_available`, `_compute_fleetone_assignment_stats`, `_compute_fleetone_driver_id`, `_compute_fleetone_driver_partner_id`, `_fleetone_create_assignment_history`, `_fleetone_resolve_partner_from_driver`, `_inverse_fleetone_driver_id`, `_onchange_driver_id_sync_fleetone_driver`, `action_open_driver_assignments`, `action_open_fleetone_driver`

### `fleetone.driver`
- Files: `models/driver_driver.py`
- Fields (29): `active`, `code`, `company_id`, `date_hired`, `date_terminated`, `department_id`, `driver_type`, `emergency_contact_name`, `emergency_contact_phone`, `emergency_contact_relation`, `employee_id`, `employee_number`, `home_location_id`, `is_driver`, `is_mechanic`, `last_status_change_date`, `last_status_reason`, `name`, `note`, `note_count`, `note_ids`, `operational_eligible`, `partner_id`, `ro_billing_rate`, `state`, `status_history_count`, `status_history_ids`, `vehicle_count`, `vehicle_ids`
- Methods (31): `_allowed_state_transitions`, `_check_company_consistency`, `_check_employment_dates`, `_check_ro_billing_rate`, `_compute_note_count`, `_compute_operational_eligible`, `_compute_status_history_count`, `_compute_vehicle_stats`, `_create_status_history`, `_is_driver_manager`, `_make_unique_code`, `_notify`, `_require_driver_manager`, `_resolve_employee_partner`, `_sanitize_code`, `_status_wizard_action`, `_transition_state`, `action_activate`, `action_open_contact`, `action_open_employee`, `action_open_leave_wizard`, `action_open_notes`, `action_open_status_history`, `action_open_suspend_wizard`, `action_open_terminate_wizard`, `action_open_vehicles`, `action_reinstate`, `action_sync_profile_links`, `create`, `unlink`, `write`

### `fleetone.driver.note`
- Files: `models/driver_note.py`
- Fields (8): `attachment_ids`, `author_id`, `company_id`, `driver_id`, `note`, `note_date`, `note_type`, `subject`
- Methods (4): `_check_note`, `action_open_driver`, `action_open_note`, `unlink`

### `fleetone.driver.rule.helper`
- Files: `models/driver_rule_helper.py`
- Fields (0): _none_
- Methods (39): `_ft_rule_get_company`, `_ft_rule_get_company_ids`, `_ft_rule_get_department`, `_ft_rule_get_driver`, `_ft_rule_get_employee`, `_ft_rule_get_main_company_id`, `_ft_rule_get_manager_employee`, `_ft_rule_get_user`, `apply_domain_to_action`, `domain_child_model_by_company`, `domain_child_model_by_driver`, `domain_child_model_by_driver_manager`, `domain_company`, `domain_department_self`, `domain_driver_self`, `domain_employee_department`, `domain_employee_manager_scope`, `domain_employee_self`, `domain_fleetone_driver_company`, `domain_fleetone_driver_compliance`, `domain_fleetone_driver_department`, `domain_fleetone_driver_manager`, `domain_fleetone_driver_self`, `domain_main_company`, `domain_none`, `explain_current_access_context`, `get_child_driver_domain`, `get_driver_assignment_domain`, `get_driver_document_domain`, `get_driver_license_domain`, `get_driver_medical_domain`, `get_driver_time_domain`, `get_driver_training_domain`, `get_driver_violation_domain`, `get_fleetone_driver_domain`, `is_compliance_officer`, `is_driver_manager`, `is_driver_user`, `is_system_user`

### `fleetone.driver.status.history`
- Files: `models/driver_status_history.py`
- Fields (8): `change_datetime`, `changed_by_id`, `company_id`, `driver_id`, `effective_date`, `previous_state`, `reason`, `to_state`
- Methods (5): `action_open_driver`, `action_open_history`, `create`, `unlink`, `write`

### `fleetone.driver.status.wizard`
- Files: `wizards/driver_status_wizard.py`
- Fields (4): `driver_id`, `effective_date`, `reason`, `target_state`
- Methods (1): `action_confirm`

### `hr.employee`
- Files: `models/hr_employee_inherit.py`
- Fields (11): `fleetone_date_hired`, `fleetone_date_terminated`, `fleetone_driver_id`, `fleetone_emergency_contact_name`, `fleetone_emergency_contact_phone`, `fleetone_emergency_contact_relation`, `fleetone_employee_no`, `fleetone_is_driver`, `fleetone_is_mechanic`, `fleetone_notes`, `fleetone_ro_billing_rate`
- Methods (11): `_check_driver_profile_link`, `_check_mechanic_rate`, `_fleetone_ensure_driver_profile`, `_fleetone_get_best_partner`, `_fleetone_prepare_driver_vals`, `_fleetone_sync_driver_profile`, `action_create_fleetone_driver`, `action_open_fleetone_driver`, `action_sync_fleetone_driver`, `create`, `write`

### `res.partner`
- Files: `models/res_partner_inherit.py`
- Fields (4): `fleetone_driver_active`, `fleetone_driver_code`, `fleetone_driver_id`, `is_fleetone_driver`
- Methods (8): `_compute_fleetone_driver_id`, `_fleetone_archive_driver_record`, `_fleetone_create_driver_record`, `_fleetone_unarchive_driver_record`, `_inverse_fleetone_driver_id`, `action_open_fleetone_driver`, `create`, `write`

## Kept-contract preservation comparison

- `fleetone.driver` — missing original fields: **0**; missing original methods: **0**.
- `fleetone.driver.rule.helper` — missing original fields: **0**; missing original methods: **0**.
- `hr.employee` — missing original fields: **0**; missing original methods: **0**.
- `res.partner` — missing original fields: **0**; missing original methods: **0**.
- `fleet.vehicle` — missing original fields: **0**; missing original methods: **0**.

## Reconciled identities

Ten original identities not loaded by Driver are all recorded in `FLEETONE_DRIVER_MASTER_MODEL_REGISTRY.md` with a named owner. This is an ownership move/defer, not permission to forget the source contract.

Result for Driver-owned kept identities: **no original field or method contract is missing in source/static comparison.**



