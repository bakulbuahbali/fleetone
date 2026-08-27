# FleetOne Base — Full Structural Inventory

- Original active files (basename not starting `0`): **63**
- Corrected candidate files at inventory time: **75**
- Original model identities/extensions: **26**
- Corrected model identities/extensions: **28**
- Added model identities: **`fleetone.highway.tax.monthly.rate`, `fleetone.master.merge.wizard`**
- Original XML IDs parsed: **176**
- Corrected XML IDs: **199**
- Original ACL CSV IDs: **10**
- Corrected ACL CSV IDs: **36**

Original source parse defects detected and repaired in the corrected candidate: `data/fleetone_sequence.xml` was empty and `views/res_company_views_inherit.xml` contained malformed XML. These defects are evidence about the baseline, not permission to drop its contracts.

## Model inventory

### `fleet.vehicle`
- Original identity: YES
- Kind: extension
- Classes: FleetVehicle
- Files: `models/fleet_vehicle_inherit.py`
- Fields (47): `fleetone_axle_count`, `fleetone_class_id`, `fleetone_cost_code_id`, `fleetone_currency_id`, `fleetone_customer_id`, `fleetone_department_id`, `fleetone_disposal_date`, `fleetone_disposal_odometer`, `fleetone_disposal_price`, `fleetone_disposal_reason`, `fleetone_empty_weight`, `fleetone_expected_mpg_max`, `fleetone_expected_mpg_min`, `fleetone_gvw`, `fleetone_has_active_pm`, `fleetone_height`, `fleetone_highway_tax_code_id`, `fleetone_highway_tax_logging`, `fleetone_hour_meter`, `fleetone_insurance_expiry`, `fleetone_insured_value`, `fleetone_internal_notes`, `fleetone_length`, `fleetone_location_id`, `fleetone_other_meter`, `fleetone_pm_group_id`, `fleetone_price_level_id`, `fleetone_primary_meter_type`, `fleetone_purchase_date`, `fleetone_purchase_odometer`, `fleetone_purchase_price`, `fleetone_purchase_vendor_id`, `fleetone_status_id`, `fleetone_tank_capacity`, `fleetone_tax_code_id`, `fleetone_terms_code_id`, `fleetone_udf_unit_1`, `fleetone_udf_unit_2`, `fleetone_udf_unit_3`, `fleetone_udf_unit_4`, `fleetone_udf_unit_5`, `fleetone_udf_unit_6`, `fleetone_unit_id`, `fleetone_warranty_end`, `fleetone_warranty_notes`, `fleetone_warranty_start`, `fleetone_width`
- Methods (8): `_check_fleetone_lifecycle_dates`, `_check_fleetone_nonnegative_values`, `_check_fleetone_unit_id_format`, `_check_fleetone_warranty_dates`, `_compute_fleetone_has_active_pm`, `create`, `fleetone_get_udf_labels`, `write`

### `fleetone.audit.log`
- Original identity: YES
- Kind: persistent
- Classes: FleetOneAuditLog
- Files: `models/mixins/audit_mixin.py`
- Fields (12): `audit_source`, `audit_source_ref`, `change_values`, `company_id`, `date`, `message`, `model`, `name`, `operation`, `res_id`, `resource_ref`, `user_id`
- Methods (5): `_onchange_model_res_id`, `_selection_target_models`, `create`, `unlink`, `write`

### `fleetone.audit.mixin`
- Original identity: YES
- Kind: abstract
- Classes: FleetOneAuditMixin
- Files: `models/mixins/audit_mixin.py`
- Fields (12): `audit_is_locked`, `audit_is_void`, `audit_lock_date`, `audit_lock_reason`, `audit_lock_user_id`, `audit_log_count`, `audit_note`, `audit_source`, `audit_source_ref`, `audit_void_date`, `audit_void_reason`, `audit_void_user_id`
- Methods (12): `_compute_audit_log_count`, `_fleetone_audit_company_flag`, `_fleetone_audit_log`, `_fleetone_audit_prepare_value`, `_fleetone_audit_should_log`, `action_lock_record`, `action_unlock_record`, `action_view_audit_logs`, `action_void_record`, `create`, `unlink`, `write`

### `fleetone.class.code`
- Original identity: YES
- Kind: persistent
- Classes: FleetOneClassCode
- Files: `models/fleetone_class_code.py`
- Fields (5): `class_type`, `default_axle_count`, `default_gvw`, `default_pm_group_id`, `is_default`
- Methods (1): `get_display_label`

### `fleetone.company.mixin`
- Original identity: YES
- Kind: abstract
- Classes: FleetOneCompanyMixin
- Files: `models/mixins/base_mixin.py`
- Fields (1): `company_id`
- Methods (1): `_fleetone_default_company`

### `fleetone.cost.code`
- Original identity: YES
- Kind: persistent
- Classes: FleetOneCostCode
- Files: `models/fleetone_cost_code.py`
- Fields (11): `account_id`, `analytic_account_id`, `applies_to_fluid`, `applies_to_labor`, `applies_to_misc`, `applies_to_parts`, `applies_to_tire`, `color`, `cost_category`, `is_warranty`, `show_on_dashboard`
- Methods (1): `get_full_label`

### `fleetone.date.range.mixin`
- Original identity: YES
- Kind: abstract
- Classes: FleetOneDateRangeMixin
- Files: `models/mixins/base_mixin.py`
- Fields (3): `active_range`, `date_end`, `date_start`
- Methods (2): `_check_date_overlap`, `_compute_active_range`

### `fleetone.department`
- Original identity: YES
- Kind: persistent
- Classes: FleetOneDepartment
- Files: `models/fleetone_department.py`
- Fields (4): `cost_center_code`, `department_type`, `is_default`, `manager_id`
- Methods (1): `get_full_label`

### `fleetone.global.wizard`
- Original identity: YES
- Kind: transient
- Classes: FleetOneGlobalWizard
- Files: `wizards/fleetone_global_wizard.py`
- Fields (9): `company_id`, `dry_run`, `include_inactive`, `limit`, `method_name`, `model_id`, `name`, `notes`, `operation`
- Methods (8): `_get_target_recordset`, `_notify`, `_op_assign_company`, `_op_call_method`, `_op_set_active`, `_require_manager`, `_target_model_name`, `action_run`

### `fleetone.highway.tax.code`
- Original identity: YES
- Kind: persistent
- Classes: FleetOneHighwayTaxCode
- Files: `models/fleetone_highway_tax_code.py`
- Fields (14): `account_id`, `color`, `currency_id`, `frequency`, `july_rate`, `jurisdiction`, `logging_use`, `max_weight_class`, `monthly_rate_count`, `monthly_rate_ids`, `require_odometer`, `show_on_dashboard`, `standard_amount`, `tax_type`
- Methods (5): `_check_nonnegative_tax_rates`, `_compute_monthly_rate_count`, `action_create_monthly_rates`, `action_view_monthly_rates`, `get_full_label`

### `fleetone.highway.tax.monthly.rate`
- Original identity: NO — justified FleetWise/Odoo 19 addition
- Kind: persistent
- Classes: FleetOneHighwayTaxMonthlyRate
- Files: `models/fleetone_highway_tax_monthly_rate.py`
- Fields (7): `company_id`, `currency_id`, `month_sequence`, `prorated_amount`, `remaining_months`, `service_month`, `tax_code_id`
- Methods (0): _none declared here_

### `fleetone.line.sequence.mixin`
- Original identity: YES
- Kind: abstract
- Classes: FleetOneLineSequenceMixin
- Files: `models/mixins/sequence_mixin.py`
- Fields (1): `sequence`
- Methods (2): `_fleetone_compute_next_line_sequence`, `_fleetone_line_sequence_step`

### `fleetone.location`
- Original identity: YES
- Kind: persistent
- Classes: FleetOneLocation
- Files: `models/fleetone_location.py`
- Fields (16): `city`, `country_id`, `gps_latitude`, `gps_longitude`, `is_default`, `is_fuel_site`, `is_inventory_location`, `is_trip_destination`, `is_trip_origin`, `is_workshop`, `location_type`, `partner_id`, `state_id`, `street`, `street2`, `zip`
- Methods (1): `get_full_label`

### `fleetone.mail.thread.mixin`
- Original identity: YES
- Kind: abstract
- Classes: FleetOneMailThreadMixin
- Files: `models/mail_thread_mixin.py`
- Fields (0): _none declared here_
- Methods (35): `_ft_mail_build_change_message`, `_ft_mail_build_escalation_message`, `_ft_mail_build_internal_message`, `_ft_mail_build_record_snapshot_lines`, `_ft_mail_collect_candidate_partners`, `_ft_mail_default_relation_field_names`, `_ft_mail_driver_field_names`, `_ft_mail_employee_field_names`, `_ft_mail_empty_partner`, `_ft_mail_escalate_date_field`, `_ft_mail_extract_partner_from_value`, `_ft_mail_extract_user_from_value`, `_ft_mail_get_candidate_partners`, `_ft_mail_get_default_activity_type`, `_ft_mail_get_primary_user`, `_ft_mail_handle_create_followers`, `_ft_mail_handle_date_escalation`, `_ft_mail_handle_state_change_message`, `_ft_mail_handle_write_followers`, `_ft_mail_has_activity_schedule`, `_ft_mail_has_message_post`, `_ft_mail_has_message_subscribe`, `_ft_mail_is_due_within_days`, `_ft_mail_is_overdue`, `_ft_mail_partner_field_names`, `_ft_mail_post_message_safe`, `_ft_mail_resolve_partner_from_driver`, `_ft_mail_resolve_partner_from_employee`, `_ft_mail_resolve_partner_from_user`, `_ft_mail_schedule_activity_safe`, `_ft_mail_should_handle_followers`, `_ft_mail_subscribe_default_followers`, `_ft_mail_subscribe_partners_safe`, `_ft_mail_user_field_names`, `_ft_mail_watched_relation_fields`

### `fleetone.master.code.mixin`
- Original identity: YES
- Kind: abstract
- Classes: FleetOneMasterCodeMixin
- Files: `models/mixins/base_mixin.py`
- Fields (5): `active`, `code`, `description`, `name`, `sequence`
- Methods (12): `_check_can_merge_master_code`, `_check_code_unique_business_scope`, `_compute_display_name`, `_fleetone_display_name_fields`, `_fleetone_require_master_manager`, `_get_fleetone_merge_blacklist_models`, `action_merge_master_code`, `action_merge_master_code_wizard`, `create`, `name_get`, `name_search`, `write`

### `fleetone.master.merge.wizard`
- Original identity: NO — justified FleetWise/Odoo 19 addition
- Kind: transient
- Classes: FleetOneMasterMergeWizard
- Files: `wizards/fleetone_master_merge_wizard.py`
- Fields (3): `reason`, `replacement_ref`, `source_ref`
- Methods (2): `_selection_master_models`, `action_replace_and_delete`

### `fleetone.pdf.document.mixin`
- Original identity: YES
- Kind: abstract
- Classes: FleetOnePDFDocumentMixin
- Files: `models/mixins/base_mixin.py`
- Fields (1): `pdf_attachment_ids`
- Methods (1): `action_view_pdf_attachments`

### `fleetone.pm.group`
- Original identity: YES
- Kind: persistent
- Classes: FleetOnePMGroup
- Files: `models/fleetone_pm_group.py`
- Fields (10): `allow_overdue_pm`, `auto_generate_on_unit_create`, `color`, `default_days_interval`, `default_hours_interval`, `default_miles_interval`, `meter_basis`, `notes_instruction`, `pm_group_type`, `show_on_pm_dashboard`
- Methods (2): `get_default_interval_dict`, `get_default_pm_group_for_type`

### `fleetone.price.level`
- Original identity: YES
- Kind: persistent
- Classes: FleetOnePriceLevel
- Files: `models/fleetone_price_level.py`
- Fields (17): `active_range`, `applies_to`, `color`, `currency_id`, `date_end`, `date_start`, `fluid_markup_percent`, `labor_multiplier`, `labor_rate`, `labor_rate_mode`, `level_type`, `max_markup_percent`, `min_markup_percent`, `parts_markup_percent`, `parts_pricing_basis`, `show_on_pricing_dashboard`, `tire_markup_percent`
- Methods (4): `_compute_active_range`, `get_effective_labor_rate`, `get_label_with_scope`, `get_markup_info`

### `fleetone.sequence.mixin`
- Original identity: YES
- Kind: abstract
- Classes: FleetOneSequenceMixin
- Files: `models/mixins/sequence_mixin.py`
- Fields (0): _none declared here_
- Methods (6): `_get_fleetone_sequence_code`, `_get_fleetone_sequence_date_field`, `_get_fleetone_sequence_date_value`, `_next_fleetone_sequence`, `action_test_sequence`, `create`

### `fleetone.stage.definition.mixin`
- Original identity: YES
- Kind: abstract
- Classes: FleetOneStageDefinitionMixin
- Files: `models/mixins/stage_mixin.py`
- Fields (7): `color`, `fold`, `is_cancelled`, `is_closed`, `is_start`, `legend`, `stage_category`
- Methods (4): `_compute_is_closed`, `_fleetone_get_default_stage`, `is_closed_stage`, `is_open_stage`

### `fleetone.stage.tracking.mixin`
- Original identity: YES
- Kind: abstract
- Classes: FleetOneStageTrackingMixin
- Files: `models/mixins/stage_mixin.py`
- Fields (7): `date_stage_last_change`, `date_stage_start`, `stage_category`, `stage_change_count`, `stage_color`, `stage_fold`, `stage_is_closed`
- Methods (8): `_fleetone_get_default_stage`, `_fleetone_get_stage_model_name`, `_fleetone_message_post_stage_change`, `_fleetone_stage_fields_to_log`, `_fleetone_update_stage_mirrors`, `action_set_stage`, `create`, `write`

### `fleetone.tax.code`
- Original identity: YES
- Kind: persistent
- Classes: FleetOneTaxCode
- Files: `models/fleetone_tax_code.py`
- Fields (12): `account_id`, `apply_to_fluid`, `apply_to_labor`, `apply_to_misc`, `apply_to_parts`, `apply_to_tire`, `color`, `jurisdiction`, `price_includes_tax`, `show_on_dashboard`, `tax_rate`, `tax_scope`
- Methods (1): `get_full_label`

### `fleetone.terms.code`
- Original identity: YES
- Kind: persistent
- Classes: FleetOneTermsCode
- Files: `models/fleetone_terms_code.py`
- Fields (8): `account_payment_term_id`, `days_discount`, `days_due`, `discount_percent`, `grace_days`, `is_default_customer`, `is_default_vendor`, `terms_type`
- Methods (1): `get_terms_summary`

### `fleetone.unit.status`
- Original identity: YES
- Kind: persistent
- Classes: FleetOneUnitStatus
- Files: `models/fleetone_unit_status.py`
- Fields (6): `color`, `is_available`, `is_operational`, `pm_active`, `show_on_dashboard`, `status_category`
- Methods (1): `get_status_label`

### `res.company`
- Original identity: YES
- Kind: extension
- Classes: ResCompany
- Files: `models/res_company_inherit.py`
- Fields (25): `fleetone_default_class_id`, `fleetone_default_cost_code_id`, `fleetone_default_department_id`, `fleetone_default_highway_tax_code_id`, `fleetone_default_inventory_location_id`, `fleetone_default_location_id`, `fleetone_default_pm_group_id`, `fleetone_default_price_level_id`, `fleetone_default_ro_note`, `fleetone_default_tax_code_id`, `fleetone_default_terms_code_id`, `fleetone_default_unit_status_id`, `fleetone_enable_fuel_pump_interface`, `fleetone_enabled`, `fleetone_link_fuel_with_inventory`, `fleetone_report_footer`, `fleetone_report_header`, `fleetone_ro_update_logging`, `fleetone_security_group_required`, `fleetone_udf_unit_label_1`, `fleetone_udf_unit_label_2`, `fleetone_udf_unit_label_3`, `fleetone_udf_unit_label_4`, `fleetone_udf_unit_label_5`, `fleetone_udf_unit_label_6`
- Methods (2): `get_fleetone_ro_default_note`, `get_fleetone_unit_udf_labels`

### `res.config.settings`
- Original identity: YES
- Kind: extension
- Classes: ResConfigSettings
- Files: `models/res_config_settings.py`
- Fields (38): `fleetone_check_tank_capacity`, `fleetone_default_class_id`, `fleetone_default_cost_code_id`, `fleetone_default_department_id`, `fleetone_default_highway_tax_code_id`, `fleetone_default_location_id`, `fleetone_default_pm_group_id`, `fleetone_default_price_level_id`, `fleetone_default_tax_code_id`, `fleetone_default_terms_code_id`, `fleetone_default_unit_status_id`, `fleetone_driver_license_warn_days`, `fleetone_enable_multicompany_isolation`, `fleetone_enforce_meter_increase`, `fleetone_gph_max`, `fleetone_gph_min`, `fleetone_max_meter_jump`, `fleetone_mpg_max`, `fleetone_mpg_min`, `fleetone_pm_buffer_days`, `fleetone_pm_buffer_hours`, `fleetone_pm_buffer_miles`, `fleetone_pm_reschedule_type`, `fleetone_ro_default_inside`, `fleetone_ro_default_location_code`, `fleetone_show_reminders_on_startup`, `fleetone_tickler_buffer_days`, `fleetone_validate_gph_range`, `fleetone_validate_mpg_range`, `fleetone_vehicle_license_warn_days`, `seq_component_code_id`, `seq_driver_code_id`, `seq_pm_code_id`, `seq_ro_code_id`, `seq_ticket_code_id`, `seq_tire_code_id`, `seq_tool_code_id`, `seq_vehicle_code_id`
- Methods (4): `_check_gph_range`, `_check_mpg_range`, `_check_non_negative_buffers`, `action_open_fleetone_sequences`

### `res.partner`
- Original identity: YES
- Kind: extension
- Classes: ResPartner
- Files: `models/res_partner_inherit.py`
- Fields (20): `fleetone_can_receive_fuel_tx`, `fleetone_can_receive_inventory_po`, `fleetone_can_receive_ro`, `fleetone_customer_category`, `fleetone_home_department_id`, `fleetone_home_location_id`, `fleetone_is_fleet_customer`, `fleetone_is_fleet_partner`, `fleetone_is_fuel_vendor`, `fleetone_is_parts_vendor`, `fleetone_is_repair_vendor`, `fleetone_is_service_vendor`, `fleetone_is_tire_vendor`, `fleetone_labor_rate`, `fleetone_notes`, `fleetone_parts_markup_percent`, `fleetone_price_level_id`, `fleetone_tax_code_id`, `fleetone_terms_code_id`, `fleetone_vendor_rating`
- Methods (6): `_compute_fleetone_is_fleet_partner`, `_fleetone_sync_partner_roles`, `create`, `is_fleet_customer`, `is_fleet_vendor`, `write`

## Preservation comparison

- Missing original model identities: **0**
- Missing original fields: **0**
- Missing original methods: **0**
- Missing parsable original XML IDs: **0**
- Missing original ACL CSV IDs: **0**

Result: **no original active structural contract was silently removed by the corrected source.** Runtime semantics still require Windows Odoo execution.
