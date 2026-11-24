# FleetOne Component — Full Structural Inventory

- Original active files: **47**
- Corrected candidate files: **72**
- Original model identities/extensions: **13**
- Corrected model identities/extensions/transients: **18**
- Original unique XML IDs: **216**
- Corrected unique XML IDs: **238**
- Original ACL IDs: **36**
- Corrected ACL IDs: **47**
- Odoo 19 `models.Constraint` declarations: **14**
- Legacy `_sql_constraints` remaining: **0**
- Meaningful test methods: **28**

## Corrected model inventory

### `fleet.vehicle`
- Files: `models/fleet_vehicle_component_enterprise.py`, `models/fleet_vehicle_inherit.py`
- Fields declared in this addon (12): `battery_component_id`, `component_attachment_count`, `component_attachment_ids`, `component_event_count`, `component_event_ids`, `component_installed_count`, `component_meter_count`, `component_meter_ids`, `component_registry_ids`, `component_total_count`, `engine_component_id`, `transmission_component_id`
- Methods declared/overridden (9): `_check_primary_components_installed()`, `_compute_component_counts()`, `_compute_primary_components()`, `_fleetone_find_primary_component()`, `action_view_all_related_components()`, `action_view_component_attachments()`, `action_view_component_events()`, `action_view_component_meters()`, `action_view_installed_components()`
- `models.Constraint` declarations (0): _none_

### `fleetone.component.attachment`
- Files: `models/component_attachment.py`
- Fields declared in this addon (21): `active`, `attachment_id`, `company_id`, `description`, `display_name_full`, `document_date`, `document_type`, `event_id`, `file_name`, `file_size`, `is_public`, `linked_document_ref`, `mimetype`, `name`, `note`, `partner_id`, `reference`, `registry_id`, `template_id`, `url`, `vehicle_id`
- Methods declared/overridden (18): `_check_attachment_company()`, `_check_reference_trim()`, `_check_target_is_set()`, `_compute_display_name_full()`, `_normalize_vals()`, `_onchange_event_id()`, `_onchange_registry_id()`, `_onchange_template_id()`, `_selection_linked_document_ref()`, `_sync_ir_attachment_res_model_res_id()`, `action_open_file()`, `action_view_event()`, `action_view_registry()`, `action_view_template()`, `action_view_vehicle()`, `create()`, `name_get()`, `write()`
- `models.Constraint` declarations (0): _none_

### `fleetone.component.brand`
- Files: `models/component_brand.py`
- Fields declared in this addon (14): `active`, `code`, `company_id`, `description`, `logo`, `model_count`, `name`, `note`, `registry_count`, `sequence`, `support_email`, `support_phone`, `template_count`, `website`
- Methods declared/overridden (11): `_check_code_format()`, `_check_website()`, `_compute_model_count()`, `_compute_registry_count()`, `_compute_template_count()`, `action_view_models()`, `action_view_registries()`, `action_view_templates()`, `create()`, `name_get()`, `write()`
- `models.Constraint` declarations (2): `_fleetone_component_brand_code_company_uniq`, `_fleetone_component_brand_name_company_uniq`

### `fleetone.component.category`
- Files: `models/component_category.py`
- Fields declared in this addon (14): `active`, `child_count`, `child_ids`, `code`, `color`, `company_id`, `complete_name`, `description`, `name`, `note`, `parent_id`, `parent_path`, `sequence`, `template_count`
- Methods declared/overridden (9): `_check_code_format()`, `_check_parent_recursion()`, `_compute_child_count()`, `_compute_complete_name()`, `_compute_template_count()`, `action_view_templates()`, `create()`, `name_get()`, `write()`
- `models.Constraint` declarations (1): `_fleetone_component_category_code_company_uniq`

### `fleetone.component.event`
- Files: `models/component_event.py`, `models/component_event_enterprise.py`
- Fields declared in this addon (23): `active`, `company_id`, `cost_code_id`, `currency_id`, `description`, `display_name_full`, `event_date`, `event_type`, `external_reference`, `hour_meter`, `labor_cost`, `linked_document_ref`, `name`, `note`, `odometer_km`, `other_cost`, `parts_cost`, `registry_id`, `replaced_registry_id`, `template_id`, `total_cost`, `user_id`, `vehicle_id`
- Methods declared/overridden (16): `_apply_event_to_registry()`, `_check_meter_non_negative()`, `_check_registry_template_match()`, `_check_vehicle_required_for_certain_events()`, `_compute_display_name_full()`, `_compute_total_cost()`, `_normalize_vals()`, `_normalize_vals_list()`, `_onchange_event_type()`, `_onchange_registry_id()`, `_selection_linked_document_ref()`, `action_open_event()`, `action_view_registry()`, `create()`, `unlink()`, `write()`
- `models.Constraint` declarations (1): `_fleetone_component_event_name_company_uniq`

### `fleetone.component.install.wizard`
- Files: `wizards/component_install_wizard.py`
- Fields declared in this addon (7): `company_id`, `hour_meter`, `install_date`, `note`, `odometer_km`, `registry_id`, `vehicle_id`
- Methods declared/overridden (1): `action_confirm()`
- `models.Constraint` declarations (0): _none_

### `fleetone.component.meter`
- Files: `models/component_meter.py`, `models/component_meter_enterprise.py`
- Fields declared in this addon (19): `active`, `company_id`, `delta_value`, `is_reset`, `linked_document_ref`, `meter_label`, `meter_type`, `name`, `note`, `previous_value`, `reading_date`, `registry_id`, `source`, `state`, `template_id`, `unit`, `user_id`, `value`, `vehicle_id`
- Methods declared/overridden (17): `_check_monotonic_reading()`, `_check_other_meter_label()`, `_check_value_non_negative()`, `_compute_delta_value()`, `_compute_unit()`, `_cron_meter_validation_reminder()`, `_get_previous_reading()`, `_selection_linked_document_ref()`, `action_open_reading()`, `action_view_registry()`, `action_view_vehicle()`, `create()`, `get_latest_reading()`, `get_latest_value()`, `name_get()`, `unlink()`, `write()`
- `models.Constraint` declarations (1): `_fleetone_component_meter_name_company_uniq`

### `fleetone.component.model`
- Files: `models/component_model.py`
- Fields declared in this addon (22): `active`, `brand_id`, `category_id`, `code`, `company_id`, `description`, `display_name_with_brand`, `image_1920`, `name`, `note`, `product_id`, `registry_count`, `sequence`, `spec_capacity`, `spec_capacity_uom`, `spec_life_hours`, `spec_life_km`, `spec_power`, `spec_serial_pattern`, `spec_weight_kg`, `template_count`, `uom_id`
- Methods declared/overridden (12): `_check_code_format()`, `_check_life_values()`, `_check_positive_specs()`, `_compute_display_name_with_brand()`, `_compute_registry_count()`, `_compute_template_count()`, `_onchange_product_id()`, `action_view_registries()`, `action_view_templates()`, `create()`, `name_get()`, `write()`
- `models.Constraint` declarations (2): `_fleetone_component_model_code_brand_company_uniq`, `_fleetone_component_model_name_brand_company_uniq`

### `fleetone.component.registry`
- Files: `models/component_registry.py`, `models/component_registry_enterprise.py`
- Fields declared in this addon (42): `active`, `attachment_count`, `attachment_ids`, `barcode`, `brand_id`, `category_id`, `company_id`, `current_vehicle_odometer_km`, `display_name_full`, `event_count`, `event_ids`, `install_date`, `install_hours`, `install_note`, `install_odometer_km`, `internal_part_no`, `last_lifecycle_event_id`, `manufacturer_part_no`, `meter_count`, `meter_ids`, `model_id`, `name`, `owner_partner_id`, `product_id`, `remove_date`, `remove_hours`, `remove_note`, `remove_odometer_km`, `serial_no`, `state`, `template_id`, `usage_hours`, `usage_km`, `vehicle_id`, `warranty_end_date`, `warranty_expiry_reason`, `warranty_limit_hours`, `warranty_limit_km`, `warranty_months`, `warranty_policy_id`, `warranty_start_date`, `warranty_status`
- Methods declared/overridden (41): `_action_install_component()`, `_action_remove_component()`, `_action_replace_component()`, `_check_component_company_consistency()`, `_check_hours_values()`, `_check_install_remove_dates()`, `_check_odometer_values()`, `_check_serial_required()`, `_check_warranty_values()`, `_compute_attachment_count()`, `_compute_current_vehicle_odometer_km()`, `_compute_display_name_full()`, `_compute_event_count()`, `_compute_last_lifecycle_event()`, `_compute_meter_count()`, `_compute_usage()`, `_compute_warranty_end_date()`, `_compute_warranty_status()`, `_create_lifecycle_event()`, `_cron_component_pm_reminder()`, `_cron_warranty_expiry_reminder()`, `_lifecycle_write()`, `_onchange_template_id()`, `_require_component_installer()`, `_require_component_manager()`, `_validate_managed_vehicle()`, `action_mark_scrapped()`, `action_new_meter_reading()`, `action_open_install_wizard()`, `action_open_registry()`, `action_open_remove_wizard()`, `action_open_replace_wizard()`, `action_set_in_stock()`, `action_view_attachments()`, `action_view_events()`, `action_view_meters()`, `action_view_vehicle()`, `create()`, `name_get()`, `unlink()`, `write()`
- `models.Constraint` declarations (2): `_fleetone_component_registry_name_company_uniq`, `_fleetone_component_registry_serial_company_uniq`

### `fleetone.component.remove.wizard`
- Files: `wizards/component_remove_wizard.py`
- Fields declared in this addon (8): `condition`, `hour_meter`, `note`, `odometer_km`, `reason`, `registry_id`, `remove_date`, `vehicle_id`
- Methods declared/overridden (1): `action_confirm()`
- `models.Constraint` declarations (0): _none_

### `fleetone.component.replace.wizard`
- Files: `wizards/component_replace_wizard.py`
- Fields declared in this addon (9): `company_id`, `event_date`, `hour_meter`, `new_registry_id`, `note`, `odometer_km`, `old_registry_id`, `reason`, `vehicle_id`
- Methods declared/overridden (1): `action_confirm()`
- `models.Constraint` declarations (0): _none_

### `fleetone.component.template`
- Files: `models/component_template.py`
- Fields declared in this addon (38): `active`, `attachment_count`, `attachment_ids`, `brand_id`, `category_id`, `code`, `color`, `company_id`, `description`, `event_count`, `event_ids`, `image_1920`, `internal_part_no`, `manufacturer_part_no`, `model_id`, `name`, `note`, `pm_due_advance_days`, `pm_due_advance_hours`, `pm_due_advance_km`, `pm_enabled`, `pm_interval_days`, `pm_interval_hours`, `pm_interval_km`, `pm_interval_type`, `pm_notes`, `product_id`, `registry_count`, `registry_ids`, `sequence`, `serial_required`, `track_installation`, `uom_id`, `warranty_hours`, `warranty_km`, `warranty_months`, `warranty_notes`, `warranty_policy_id`
- Methods declared/overridden (14): `_check_code_format()`, `_check_non_negative_values()`, `_check_pm_interval_logic()`, `_compute_attachment_count()`, `_compute_event_count()`, `_compute_registry_count()`, `_onchange_model_id()`, `_onchange_product_id()`, `action_view_attachments()`, `action_view_events()`, `action_view_registries()`, `create()`, `name_get()`, `write()`
- `models.Constraint` declarations (2): `_fleetone_component_template_code_company_uniq`, `_fleetone_component_template_name_company_uniq`

### `fleetone.component.warranty`
- Files: `models/component_warranty.py`
- Fields declared in this addon (24): `active`, `code`, `company_id`, `description`, `display_name_full`, `expiry_rule`, `has_any_limit`, `linked_document_ref`, `name`, `note`, `partner_id`, `reminder_activity_type_id`, `reminder_days_before`, `reminder_enabled`, `reminder_hours_before`, `reminder_km_before`, `reminder_note`, `reminder_summary`, `require_install_date`, `sequence`, `start_rule`, `warranty_hours`, `warranty_km`, `warranty_months`
- Methods declared/overridden (10): `_check_non_negative_limits()`, `_check_non_negative_reminders()`, `_compute_display_name_full()`, `_compute_has_any_limit()`, `_selection_linked_document_ref()`, `compute_end_date()`, `create()`, `name_get()`, `prepare_registry_warranty_vals()`, `write()`
- `models.Constraint` declarations (2): `_fleetone_component_warranty_code_company_uniq`, `_fleetone_component_warranty_name_company_uniq`

### `fleetone.vehicle.component`
- Files: `models/vehicle_component_compat.py`
- Fields declared in this addon (18): `active`, `company_id`, `component_type_id`, `install_date`, `install_meter_id`, `install_meter_value`, `internal_ref`, `manufacturer`, `model`, `name`, `note`, `registry_id`, `remove_date`, `remove_meter_id`, `remove_meter_value`, `serial_number`, `state`, `vehicle_id`
- Methods declared/overridden (10): `_check_component_type_template()`, `_check_dates()`, `_check_meter_values()`, `_compute_company_id()`, `_compute_legacy_labels()`, `_onchange_state_set_dates()`, `action_mark_installed()`, `action_mark_removed()`, `action_mark_scrapped()`, `create()`
- `models.Constraint` declarations (0): _none_

### `fleetone.vehicle.component.type`
- Files: `models/vehicle_component_compat.py`
- Fields declared in this addon (7): `active`, `code`, `company_id`, `description`, `name`, `sequence`, `template_id`
- Methods declared/overridden (3): `_ensure_canonical_template()`, `create()`, `write()`
- `models.Constraint` declarations (1): `_fleetone_vehicle_component_type_code_company_uniq`

### `maintenance.request`
- Files: `models/integration_enterprise.py`, `models/maintenance_request_inherit.py`
- Fields declared in this addon (10): `fleetone_component_event_id`, `fleetone_component_issue_type`, `fleetone_component_meter_id`, `fleetone_component_meter_label`, `fleetone_component_meter_type`, `fleetone_component_meter_value`, `fleetone_component_note`, `fleetone_component_registry_id`, `fleetone_component_template_id`, `fleetone_vehicle_id`
- Methods declared/overridden (12): `_check_component_template_matches_registry()`, `_check_meter_label_for_other()`, `_fleetone_component_post_close()`, `_fleetone_component_post_create()`, `_fleetone_component_require_installer()`, `_fleetone_prepare_meter_vals()`, `_onchange_fleetone_component_registry_id()`, `action_open_component_event()`, `action_open_component_meter()`, `action_open_component_registry()`, `create()`, `write()`
- `models.Constraint` declarations (0): _none_

### `res.config.settings`
- Files: `models/res_config_settings.py`
- Fields declared in this addon (17): `fleetone_component_attachment_default_public`, `fleetone_component_attachment_sync_ir_attachment`, `fleetone_component_default_company_policy`, `fleetone_component_enable_maintenance_integration`, `fleetone_component_enable_stock_integration`, `fleetone_component_event_auto_sync_registry`, `fleetone_component_event_default_timezone_note`, `fleetone_component_meter_default_type`, `fleetone_component_meter_enforce_monotonic`, `fleetone_component_registry_auto_sequence`, `fleetone_component_registry_default_state`, `fleetone_component_registry_serial_unique_company`, `fleetone_component_settings_hint`, `fleetone_component_warranty_default_hours`, `fleetone_component_warranty_default_km`, `fleetone_component_warranty_default_months`, `fleetone_component_warranty_expiry_rule`
- Methods declared/overridden (3): `_compute_fleetone_component_settings_hint()`, `get_values()`, `set_values()`
- `models.Constraint` declarations (0): _none_

### `stock.move`
- Files: `models/integration_enterprise.py`, `models/stock_move_inherit.py`
- Fields declared in this addon (6): `fleetone_component_event_id`, `fleetone_component_flow`, `fleetone_component_note`, `fleetone_component_registry_id`, `fleetone_component_template_id`, `fleetone_vehicle_id`
- Methods declared/overridden (6): `_action_done()`, `_check_component_link_consistency()`, `_fleetone_component_after_done()`, `_onchange_component_registry()`, `action_open_component_event()`, `action_open_component_registry()`
- `models.Constraint` declarations (0): _none_

## Preservation comparison

- Missing original model identities: **0**
- Missing original fields: **0**
- Missing original methods: **0**
- Missing original XML IDs: **0**
- Missing original ACL IDs: **0**

Result: **ORIGINAL_ACTIVE_FEATURE_LOSS: NONE** at source/static contract level. Runtime semantics remain a separate acceptance gate.




