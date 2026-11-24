# FleetOne Component — Original Active Contract Inventory

Authoritative baseline: original `fleetone_component` files whose basename does not start with `0`.

- Original active files: **47**
- Original model identities/extensions: **13**
- Original unique XML IDs: **216**
- Original ACL IDs: **36**
- Original legacy `_sql_constraints` declarations: **8**

## `fleet.vehicle`

- Source files: `models/fleet_vehicle_inherit.py`
- Classes: `FleetVehicle`
- Fields (12): `battery_component_id`, `component_attachment_count`, `component_attachment_ids`, `component_event_count`, `component_event_ids`, `component_installed_count`, `component_meter_count`, `component_meter_ids`, `component_registry_ids`, `component_total_count`, `engine_component_id`, `transmission_component_id`
- Methods (7): `_check_primary_components_installed()`, `_compute_component_counts()`, `action_view_all_related_components()`, `action_view_component_attachments()`, `action_view_component_events()`, `action_view_component_meters()`, `action_view_installed_components()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `fleetone.component.attachment`

- Source files: `models/component_attachment.py`
- Classes: `FleetOneComponentAttachment`
- Fields (21): `active`, `attachment_id`, `company_id`, `description`, `display_name_full`, `document_date`, `document_type`, `event_id`, `file_name`, `file_size`, `is_public`, `linked_document_ref`, `mimetype`, `name`, `note`, `partner_id`, `reference`, `registry_id`, `template_id`, `url`, `vehicle_id`
- Methods (18): `_check_attachment_company()`, `_check_reference_trim()`, `_check_target_is_set()`, `_compute_display_name_full()`, `_normalize_vals()`, `_onchange_event_id()`, `_onchange_registry_id()`, `_onchange_template_id()`, `_selection_linked_document_ref()`, `_sync_ir_attachment_res_model_res_id()`, `action_open_file()`, `action_view_event()`, `action_view_registry()`, `action_view_template()`, `action_view_vehicle()`, `create()`, `name_get()`, `write()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `fleetone.component.brand`

- Source files: `models/component_brand.py`
- Classes: `FleetOneComponentBrand`
- Fields (14): `active`, `code`, `company_id`, `description`, `logo`, `model_count`, `name`, `note`, `registry_count`, `sequence`, `support_email`, `support_phone`, `template_count`, `website`
- Methods (11): `_check_code_format()`, `_check_website()`, `_compute_model_count()`, `_compute_registry_count()`, `_compute_template_count()`, `action_view_models()`, `action_view_registries()`, `action_view_templates()`, `create()`, `name_get()`, `write()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `fleetone.component.category`

- Source files: `models/component_category.py`
- Classes: `FleetOneComponentCategory`
- Fields (14): `active`, `child_count`, `child_ids`, `code`, `color`, `company_id`, `complete_name`, `description`, `name`, `note`, `parent_id`, `parent_path`, `sequence`, `template_count`
- Methods (9): `_check_code_format()`, `_check_parent_recursion()`, `_compute_child_count()`, `_compute_complete_name()`, `_compute_template_count()`, `action_view_templates()`, `create()`, `name_get()`, `write()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `fleetone.component.event`

- Source files: `models/component_event.py`
- Classes: `FleetOneComponentEvent`
- Fields (22): `active`, `company_id`, `currency_id`, `description`, `display_name_full`, `event_date`, `event_type`, `external_reference`, `hour_meter`, `labor_cost`, `linked_document_ref`, `name`, `note`, `odometer_km`, `other_cost`, `parts_cost`, `registry_id`, `replaced_registry_id`, `template_id`, `total_cost`, `user_id`, `vehicle_id`
- Methods (14): `_apply_event_to_registry()`, `_check_meter_non_negative()`, `_check_registry_template_match()`, `_check_vehicle_required_for_certain_events()`, `_compute_display_name_full()`, `_compute_total_cost()`, `_normalize_vals()`, `_normalize_vals_list()`, `_onchange_event_type()`, `_onchange_registry_id()`, `_selection_linked_document_ref()`, `action_view_registry()`, `create()`, `write()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `fleetone.component.meter`

- Source files: `models/component_meter.py`
- Classes: `FleetOneComponentMeter`
- Fields (19): `active`, `company_id`, `delta_value`, `is_reset`, `linked_document_ref`, `meter_label`, `meter_type`, `name`, `note`, `previous_value`, `reading_date`, `registry_id`, `source`, `state`, `template_id`, `unit`, `user_id`, `value`, `vehicle_id`
- Methods (14): `_check_monotonic_reading()`, `_check_other_meter_label()`, `_check_value_non_negative()`, `_compute_delta_value()`, `_compute_unit()`, `_get_previous_reading()`, `_selection_linked_document_ref()`, `action_view_registry()`, `action_view_vehicle()`, `create()`, `get_latest_reading()`, `get_latest_value()`, `name_get()`, `write()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `fleetone.component.model`

- Source files: `models/component_model.py`
- Classes: `FleetOneComponentModel`
- Fields (22): `active`, `brand_id`, `category_id`, `code`, `company_id`, `description`, `display_name_with_brand`, `image_1920`, `name`, `note`, `product_id`, `registry_count`, `sequence`, `spec_capacity`, `spec_capacity_uom`, `spec_life_hours`, `spec_life_km`, `spec_power`, `spec_serial_pattern`, `spec_weight_kg`, `template_count`, `uom_id`
- Methods (12): `_check_code_format()`, `_check_life_values()`, `_check_positive_specs()`, `_compute_display_name_with_brand()`, `_compute_registry_count()`, `_compute_template_count()`, `_onchange_product_id()`, `action_view_registries()`, `action_view_templates()`, `create()`, `name_get()`, `write()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `fleetone.component.registry`

- Source files: `models/component_registry.py`
- Classes: `FleetOneComponentRegistry`
- Fields (39): `active`, `attachment_count`, `attachment_ids`, `barcode`, `brand_id`, `category_id`, `company_id`, `current_vehicle_odometer_km`, `display_name_full`, `event_count`, `event_ids`, `install_date`, `install_hours`, `install_note`, `install_odometer_km`, `internal_part_no`, `manufacturer_part_no`, `model_id`, `name`, `owner_partner_id`, `product_id`, `remove_date`, `remove_hours`, `remove_note`, `remove_odometer_km`, `serial_no`, `state`, `template_id`, `usage_hours`, `usage_km`, `vehicle_id`, `warranty_end_date`, `warranty_expiry_reason`, `warranty_limit_hours`, `warranty_limit_km`, `warranty_months`, `warranty_policy_id`, `warranty_start_date`, `warranty_status`
- Methods (21): `_check_hours_values()`, `_check_install_remove_dates()`, `_check_odometer_values()`, `_check_serial_required()`, `_check_warranty_values()`, `_compute_attachment_count()`, `_compute_current_vehicle_odometer_km()`, `_compute_display_name_full()`, `_compute_event_count()`, `_compute_usage()`, `_compute_warranty_end_date()`, `_compute_warranty_status()`, `_onchange_template_id()`, `action_mark_scrapped()`, `action_set_in_stock()`, `action_view_attachments()`, `action_view_events()`, `action_view_vehicle()`, `create()`, `name_get()`, `write()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `fleetone.component.template`

- Source files: `models/component_template.py`
- Classes: `FleetOneComponentTemplate`
- Fields (38): `active`, `attachment_count`, `attachment_ids`, `brand_id`, `category_id`, `code`, `color`, `company_id`, `description`, `event_count`, `event_ids`, `image_1920`, `internal_part_no`, `manufacturer_part_no`, `model_id`, `name`, `note`, `pm_due_advance_days`, `pm_due_advance_hours`, `pm_due_advance_km`, `pm_enabled`, `pm_interval_days`, `pm_interval_hours`, `pm_interval_km`, `pm_interval_type`, `pm_notes`, `product_id`, `registry_count`, `registry_ids`, `sequence`, `serial_required`, `track_installation`, `uom_id`, `warranty_hours`, `warranty_km`, `warranty_months`, `warranty_notes`, `warranty_policy_id`
- Methods (14): `_check_code_format()`, `_check_non_negative_values()`, `_check_pm_interval_logic()`, `_compute_attachment_count()`, `_compute_event_count()`, `_compute_registry_count()`, `_onchange_model_id()`, `_onchange_product_id()`, `action_view_attachments()`, `action_view_events()`, `action_view_registries()`, `create()`, `name_get()`, `write()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `fleetone.component.warranty`

- Source files: `models/component_warranty.py`
- Classes: `FleetOneComponentWarranty`
- Fields (24): `active`, `code`, `company_id`, `description`, `display_name_full`, `expiry_rule`, `has_any_limit`, `linked_document_ref`, `name`, `note`, `partner_id`, `reminder_activity_type_id`, `reminder_days_before`, `reminder_enabled`, `reminder_hours_before`, `reminder_km_before`, `reminder_note`, `reminder_summary`, `require_install_date`, `sequence`, `start_rule`, `warranty_hours`, `warranty_km`, `warranty_months`
- Methods (10): `_check_non_negative_limits()`, `_check_non_negative_reminders()`, `_compute_display_name_full()`, `_compute_has_any_limit()`, `_selection_linked_document_ref()`, `compute_end_date()`, `create()`, `name_get()`, `prepare_registry_warranty_vals()`, `write()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `maintenance.request`

- Source files: `models/maintenance_request_inherit.py`
- Classes: `MaintenanceRequest`
- Fields (10): `fleetone_component_event_id`, `fleetone_component_issue_type`, `fleetone_component_meter_id`, `fleetone_component_meter_label`, `fleetone_component_meter_type`, `fleetone_component_meter_value`, `fleetone_component_note`, `fleetone_component_registry_id`, `fleetone_component_template_id`, `fleetone_vehicle_id`
- Methods (11): `_check_component_template_matches_registry()`, `_check_meter_label_for_other()`, `_fleetone_component_post_close()`, `_fleetone_component_post_create()`, `_fleetone_prepare_meter_vals()`, `_onchange_fleetone_component_registry_id()`, `action_open_component_event()`, `action_open_component_meter()`, `action_open_component_registry()`, `create()`, `write()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `res.config.settings`

- Source files: `models/res_config_settings.py`
- Classes: `ResConfigSettings`
- Fields (17): `fleetone_component_attachment_default_public`, `fleetone_component_attachment_sync_ir_attachment`, `fleetone_component_default_company_policy`, `fleetone_component_enable_maintenance_integration`, `fleetone_component_enable_stock_integration`, `fleetone_component_event_auto_sync_registry`, `fleetone_component_event_default_timezone_note`, `fleetone_component_meter_default_type`, `fleetone_component_meter_enforce_monotonic`, `fleetone_component_registry_auto_sequence`, `fleetone_component_registry_default_state`, `fleetone_component_registry_serial_unique_company`, `fleetone_component_settings_hint`, `fleetone_component_warranty_default_hours`, `fleetone_component_warranty_default_km`, `fleetone_component_warranty_default_months`, `fleetone_component_warranty_expiry_rule`
- Methods (3): `_compute_fleetone_component_settings_hint()`, `get_values()`, `set_values()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_

## `stock.move`

- Source files: `models/stock_move_inherit.py`
- Classes: `StockMove`
- Fields (6): `fleetone_component_event_id`, `fleetone_component_flow`, `fleetone_component_note`, `fleetone_component_registry_id`, `fleetone_component_template_id`, `fleetone_vehicle_id`
- Methods (6): `_action_done()`, `_check_component_link_consistency()`, `_fleetone_component_after_done()`, `_onchange_component_registry()`, `action_open_component_event()`, `action_open_component_registry()`
- Odoo-19 constraints in original active source (0): _none; legacy declaration used where applicable_





