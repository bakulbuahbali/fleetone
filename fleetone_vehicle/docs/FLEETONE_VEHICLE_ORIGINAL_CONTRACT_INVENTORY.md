



# FleetOne Vehicle — Original Active Contract Inventory

This preservation ledger is generated from the user-supplied full FleetOne source export. Any file whose basename begins with a digit is excluded as backup/history. It inventories the original contract before ownership reconciliation; it does not require incorrect later-domain engines to remain executable in addon #5.

## Objective original-source counts

- Active files: **58**
- Python files: **25**
- XML files: **22**
- CSV files: **1**
- Persistent/transient/inherited model targets inventoried: **37**
- Field declarations inventoried by primary model target: **481**
- Method declarations inventoried by primary model target: **178**
- Legacy `_sql_constraints` declaration blocks: **22** (35 named constraint entries)

Every target below has an explicit preservation/ownership decision. `MOVE_TO_NAMED_OWNER` and `DEFER_WITH_CONTRACT` retain the original contract for the named downstream owner; they do not authorize `fleetone_vehicle` to recreate those engines.

## `fleet.vehicle`

- Decision: **KEEP_AND_HARDEN**
- Final owner/treatment: **fleetone_vehicle / canonical fleet.vehicle**
- Source files: `models/fleet_vehicle_inherit.py`, `models/stock_inherit.py`, `models/vehicle_picture.py`, `models/vehicle_pm_group.py`, `models/vehicle_tracker.py`
- `_inherit` targets observed: `fleet.vehicle`
- Fields (38): `acquisition_cost`, `acquisition_date`, `active_in_fleetone`, `axle_count`, `currency_id`, `department_id`, `disposal_date`, `disposal_value`, `fleetone_note`, `fleetone_picture_count`, `fleetone_picture_ids`, `fleetone_pm_group_id`, `fleetone_tracker_assignment_ids`, `fleetone_tracker_device_id`, `fleetone_tracker_last_location_text`, `fleetone_tracker_last_ping_datetime`, `gvwr_kg`, `has_insurance`, `has_warranty`, `height_m`, `image_1920`, `in_service_date`, `length_m`, `location_id`, `model_year`, `out_of_service_date`, `serial_number`, `stock_home_location_id`, `stock_location_id`, `stock_lot_id`, `stock_lot_name`, `tire_size_front`, `tire_size_rear`, `unit_id`, `unit_type`, `warranty_expiration_date`, `weight_kg`, `width_m`
- Methods (15): `_check_stock_lot_unique()`, `_check_unit_id_not_blank_when_set()`, `_compute_fleetone_picture_count()`, `_compute_fleetone_tracker_device()`, `_compute_fleetone_tracker_snapshot()`, `_compute_stock_lot_name()`, `_ensure_vehicle_lot()`, `_get_vehicle_lot_product()`, `_inverse_fleetone_tracker_device()`, `_inverse_stock_lot_name()`, `_onchange_unit_id_sync_license_plate()`, `action_open_stock_lot()`, `create()`, `name_get()`, `write()`
- Legacy SQL constraints (1): `fleetone_unit_id_unique_company`

## `fleetone.vehicle.body.type`

- Decision: **MERGE_WITHOUT_LOSS**
- Final owner/treatment: **Odoo Fleet model/category metadata**
- Source files: `models/vehicle_master.py`
- Fields (6): `active`, `code`, `company_id`, `name`, `note`, `sequence`
- Methods (0): _none_
- Legacy SQL constraints (2): `body_type_code_uniq_company`, `body_type_name_uniq_company`

## `fleetone.vehicle.class`

- Decision: **MERGE_WITHOUT_LOSS**
- Final owner/treatment: **fleetone_base / fleetone.class.code**
- Source files: `models/vehicle_master.py`
- Fields (6): `active`, `code`, `company_id`, `description`, `name`, `sequence`
- Methods (0): _none_
- Legacy SQL constraints (2): `vehicle_class_code_uniq_company`, `vehicle_class_name_uniq_company`

## `fleetone.vehicle.color`

- Decision: **MERGE_WITHOUT_LOSS**
- Final owner/treatment: **Odoo Fleet color**
- Source files: `models/vehicle_master.py`
- Fields (7): `active`, `code`, `color_hex`, `company_id`, `name`, `note`, `sequence`
- Methods (1): `_check_hex()`
- Legacy SQL constraints (2): `vehicle_color_code_uniq_company`, `vehicle_color_name_uniq_company`

## `fleetone.vehicle.component`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_component**
- Source files: `models/vehicle_component.py`
- `_inherit` targets observed: `mail.activity.mixin`, `mail.thread`
- Fields (21): `active`, `company_id`, `component_type_id`, `create_date`, `create_uid`, `install_date`, `install_meter_id`, `install_meter_value`, `internal_ref`, `manufacturer`, `model`, `name`, `note`, `remove_date`, `remove_meter_id`, `remove_meter_value`, `serial_number`, `state`, `vehicle_id`, `write_date`, `write_uid`
- Methods (8): `_check_dates()`, `_check_meter_values()`, `_compute_company_id()`, `_onchange_state_set_dates()`, `action_mark_installed()`, `action_mark_removed()`, `action_mark_scrapped()`, `create()`
- Legacy SQL constraints (2): `uniq_vehicle_component_ref`, `uniq_vehicle_component_serial`

## `fleetone.vehicle.component.type`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_component**
- Source files: `models/vehicle_component.py`
- Fields (6): `active`, `code`, `company_id`, `description`, `name`, `sequence`
- Methods (0): _none_
- Legacy SQL constraints (0): _none_

## `fleetone.vehicle.contract`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_contract**
- Source files: `models/vehicle_contract.py`
- `_inherit` targets observed: `mail.activity.mixin`, `mail.thread`
- Fields (38): `active`, `amount`, `attachment_ids`, `auto_renew`, `billing_cycle`, `company_id`, `contract_type`, `cost_code_id`, `currency_id`, `customer_id`, `date_end`, `date_start`, `days_to_expire`, `description`, `document_ids`, `end_date`, `grace_period_days`, `internal_account_code`, `is_expiring_soon`, `name`, `notes`, `partner_id`, `payment_term_id`, `recurring_amount`, `recurring_interval_number`, `recurring_interval_type`, `reference`, `reminder_days`, `renewal_date`, `renewal_notice_days`, `start_date`, `state`, `termination_date`, `terms`, `total_value`, `vehicle_id`, `vehicle_vin_sn`, `vendor_id`
- Methods (22): `_check_date_range()`, `_check_termination_date()`, `_compute_days_to_expire()`, `_compute_is_expiring_soon()`, `_create_or_update_contract_tickler()`, `_cron_sync_contract_ticklers()`, `_cron_update_contract_status()`, `_next_contract_sequence()`, `_onchange_billing_cycle()`, `_onchange_date_end_set_renewal_date()`, `_onchange_partner_id_payment_term()`, `_prepare_contract_tickler_vals()`, `_update_contract_state()`, `action_activate()`, `action_cancel()`, `action_create_renewal_tickler()`, `action_expire()`, `action_open_contract_ticklers()`, `action_set_draft()`, `action_terminate()`, `create()`, `write()`
- Legacy SQL constraints (0): _none_

## `fleetone.vehicle.drive.type`

- Decision: **DEFER_WITH_CONTRACT**
- Final owner/treatment: **future vehicle technical enhancement if justified**
- Source files: `models/vehicle_master.py`
- Fields (6): `active`, `code`, `company_id`, `name`, `note`, `sequence`
- Methods (0): _none_
- Legacy SQL constraints (2): `drive_type_code_uniq_company`, `drive_type_name_uniq_company`

## `fleetone.vehicle.fuel.type`

- Decision: **MERGE_WITHOUT_LOSS**
- Final owner/treatment: **Odoo Fleet fuel type**
- Source files: `models/vehicle_master.py`
- Fields (8): `active`, `code`, `company_id`, `is_electric`, `is_hybrid`, `name`, `note`, `sequence`
- Methods (0): _none_
- Legacy SQL constraints (2): `fuel_type_code_uniq_company`, `fuel_type_name_uniq_company`

## `fleetone.vehicle.license`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_license**
- Source files: `models/vehicle_license.py`
- `_inherit` targets observed: `mail.activity.mixin`, `mail.thread`
- Fields (22): `active`, `company_id`, `days_to_expiry`, `description`, `display_name_custom`, `document_ids`, `expiry_date`, `expiry_warning_days`, `is_expired`, `issue_date`, `issuing_authority`, `issuing_location`, `license_number`, `license_type`, `license_type_name`, `name`, `notes`, `reminder_days`, `start_date`, `state`, `vehicle_id`, `vendor_id`
- Methods (11): `_check_dates()`, `_check_reminder_days()`, `_compute_days_to_expiry()`, `_compute_display_name_custom()`, `_compute_is_expired()`, `_compute_name()`, `_compute_state()`, `_onchange_issue_date_set_start_date()`, `action_cancel()`, `action_reactivate()`, `name_get()`
- Legacy SQL constraints (1): `license_unique_per_vehicle_type_number`

## `fleetone.vehicle.make`

- Decision: **MERGE_WITHOUT_LOSS**
- Final owner/treatment: **Odoo fleet.vehicle.model.brand**
- Source files: `models/vehicle_master.py`
- Fields (6): `active`, `code`, `company_id`, `country_id`, `name`, `note`
- Methods (0): _none_
- Legacy SQL constraints (2): `make_code_uniq_company`, `make_name_uniq_company`

## `fleetone.vehicle.master`

- Decision: **MERGE_WITHOUT_LOSS**
- Final owner/treatment: **fleetone_vehicle / canonical fleet.vehicle**
- Source files: `models/vehicle_master.py`
- `_inherit` targets observed: `mail.activity.mixin`, `mail.thread`
- Fields (27): `acquisition_date`, `acquisition_value`, `active`, `body_type_id`, `color_id`, `company_id`, `display_name`, `drive_type_id`, `fleet_vehicle_id`, `fuel_type_id`, `insurer_partner_id`, `lessor_partner_id`, `license_plate`, `make_id`, `model_id`, `name`, `note`, `operator_partner_id`, `owner_partner_id`, `ownership_type_id`, `state`, `transmission_type_id`, `trim_id`, `unit_code`, `vehicle_class_id`, `vin_sn`, `year`
- Methods (8): `_check_make_model_consistency()`, `_check_model_trim_consistency()`, `_check_year()`, `_compute_display_name()`, `_next_unit_code()`, `action_open_fleet_vehicle()`, `create()`, `write()`
- Legacy SQL constraints (2): `fleet_vehicle_uniq_company`, `unit_code_uniq_company`

## `fleetone.vehicle.meter`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_meter**
- Source files: `models/vehicle_meter.py`
- `_inherit` targets observed: `mail.activity.mixin`, `mail.thread`
- Fields (17): `active`, `company_id`, `current_date`, `current_value`, `device_install_date`, `device_remove_date`, `device_serial`, `is_primary`, `last_line_id`, `line_ids`, `meter_type`, `name`, `note`, `sequence`, `sync_to_fleet_odometer`, `uom`, `vehicle_id`
- Methods (8): `_check_device_dates()`, `_check_primary_meter()`, `_compute_company_id()`, `_compute_current_value()`, `_get_last_posted_line()`, `_prepare_fleet_odometer_vals()`, `action_open_readings()`, `create()`
- Legacy SQL constraints (1): `fleetone_vehicle_meter_unique_name`

## `fleetone.vehicle.meter.line`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_meter**
- Source files: `models/vehicle_meter.py`
- `_inherit` targets observed: `mail.activity.mixin`, `mail.thread`
- Fields (11): `company_id`, `date`, `delta`, `fleet_odometer_id`, `meter_id`, `note`, `reference`, `source`, `state`, `value`, `vehicle_id`
- Methods (8): `_check_monotonic_when_posted()`, `_compute_delta()`, `_get_previous_posted_line()`, `action_post()`, `action_set_to_draft()`, `action_void()`, `create()`, `write()`
- Legacy SQL constraints (1): `fleetone_vehicle_meter_line_non_negative`

## `fleetone.vehicle.model`

- Decision: **MERGE_WITHOUT_LOSS**
- Final owner/treatment: **Odoo fleet.vehicle.model**
- Source files: `models/vehicle_master.py`
- Fields (8): `active`, `code`, `company_id`, `make_id`, `name`, `note`, `production_year_from`, `production_year_to`
- Methods (1): `_check_year_range()`
- Legacy SQL constraints (2): `model_code_uniq_company_make`, `model_uniq_company_make`

## `fleetone.vehicle.ownership.type`

- Decision: **MERGE_WITHOUT_LOSS**
- Final owner/treatment: **fleetone_vehicle partner-role fields**
- Source files: `models/vehicle_master.py`
- Fields (10): `active`, `code`, `company_id`, `is_company_owned`, `is_leased`, `is_rented`, `is_third_party`, `name`, `note`, `sequence`
- Methods (0): _none_
- Legacy SQL constraints (2): `ownership_type_code_uniq_company`, `ownership_type_name_uniq_company`

## `fleetone.vehicle.picture`

- Decision: **KEEP_AND_HARDEN**
- Final owner/treatment: **fleetone_vehicle / fleetone.vehicle.picture**
- Source files: `models/vehicle_picture.py`
- Fields (16): `active`, `company_id`, `date_taken`, `description`, `display_name`, `file_name`, `image_1920`, `mime_type`, `name`, `picture_category`, `picture_code`, `picture_file`, `picture_type`, `sequence`, `taken_by_id`, `vehicle_id`
- Methods (4): `_compute_display_name()`, `_generate_picture_code()`, `create()`, `write()`
- Legacy SQL constraints (1): `uniq_vehicle_picture_code`

## `fleetone.vehicle.pm.group`

- Decision: **MERGE_WITHOUT_LOSS**
- Final owner/treatment: **fleetone_base PM group; schedule owner fleetone_pm**
- Source files: `models/vehicle_pm_group.py`
- Fields (12): `active`, `code`, `company_id`, `criticality`, `description`, `interval_number`, `interval_type`, `name`, `notes`, `sequence`, `vehicle_count`, `vehicle_ids`
- Methods (6): `_check_interval_number()`, `_compute_vehicle_count()`, `_name_search()`, `action_open_vehicles()`, `action_open_wiz_pm_create_update()`, `name_get()`
- Legacy SQL constraints (1): `uniq_company_code`

## `fleetone.vehicle.pm.schedule`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_pm**
- Source files: `models/vehicle_pm_schedule.py`
- `_inherit` targets observed: `mail.activity.mixin`, `mail.thread`
- Fields (38): `active`, `company_id`, `current_date`, `current_fuel`, `current_hours`, `current_miles`, `current_other`, `due_status`, `frequency`, `interval_days`, `interval_fuel`, `interval_hours`, `interval_miles`, `interval_other`, `last_due_date`, `last_due_fuel`, `last_due_hours`, `last_due_miles`, `last_due_other`, `last_service_date`, `last_service_fuel`, `last_service_hours`, `last_service_miles`, `last_service_other`, `name`, `next_due_date`, `next_due_fuel`, `next_due_hours`, `next_due_miles`, `next_due_other`, `notes`, `other_meter_name`, `pm_group_id`, `repair_code`, `schedule_type`, `service_level`, `uom_other`, `vehicle_id`
- Methods (17): `_check_frequency_at()`, `_check_interval_nonzero()`, `_compute_current_snap()`, `_compute_due_status()`, `_compute_name()`, `_compute_next_due()`, `_get_vehicle_fuel_best_effort()`, `_get_vehicle_hourmeter_best_effort()`, `_get_vehicle_odometer_best_effort()`, `_get_vehicle_other_best_effort()`, `_is_due_by_date()`, `_is_due_by_meter()`, `_onchange_vehicle_id_set_pm_group()`, `action_lock_identity()`, `create()`, `mark_pm_done()`, `write()`
- Legacy SQL constraints (1): `uniq_vehicle_repair_code`

## `fleetone.vehicle.tickler`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_tickler**
- Source files: `models/vehicle_tickler.py`
- `_inherit` targets observed: `mail.activity.mixin`, `mail.thread`
- Fields (26): `active`, `category_id`, `code`, `company_id`, `days_to_due`, `description`, `done`, `done_date`, `due_date`, `escalation_date`, `escalation_days`, `lead_days`, `name`, `notes`, `owner_id`, `priority`, `ref_model`, `ref_res_id`, `responsible_id`, `severity`, `start_warn_date`, `state`, `status`, `template_id`, `tickler_type`, `vehicle_id`
- Methods (17): `_check_days()`, `_check_done_state_consistency()`, `_check_reference_pair()`, `_compute_category_from_template()`, `_compute_days_to_due()`, `_compute_status()`, `_compute_warn_dates()`, `_fleetone_tickler_is_overdue()`, `_fleetone_tickler_should_warn()`, `_normalize_done_state_vals()`, `_onchange_template_id()`, `action_cancel()`, `action_done()`, `action_open()`, `action_set_to_draft()`, `create()`, `write()`
- Legacy SQL constraints (0): _none_

## `fleetone.vehicle.tickler.category`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_tickler**
- Source files: `models/vehicle_tickler.py`
- Fields (6): `active`, `code`, `color`, `company_id`, `name`, `sequence`
- Methods (0): _none_
- Legacy SQL constraints (1): `uniq_category_code_company`

## `fleetone.vehicle.tickler.template`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_tickler**
- Source files: `models/vehicle_tickler.py`
- Fields (10): `active`, `category_id`, `code`, `company_id`, `description`, `escalation_days`, `lead_days`, `name`, `sequence`, `severity`
- Methods (0): _none_
- Legacy SQL constraints (1): `uniq_template_code_company`

## `fleetone.vehicle.tool.link`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_tool / fleetone_tool_inventory**
- Source files: `models/vehicle_tool_link.py`
- `_inherit` targets observed: `mail.activity.mixin`, `mail.thread`
- Fields (18): `active`, `assigned_date`, `company_id`, `date_end`, `date_start`, `display_name`, `external_ref`, `link_type`, `name`, `notes`, `quantity`, `ref_id`, `ref_model`, `ref_record`, `responsible_id`, `return_date`, `state`, `vehicle_id`
- Methods (11): `_check_date_range()`, `_check_duplicate_active_link()`, `_compute_display_name()`, `_compute_ref_meta()`, `_get_ref_record_display()`, `_onchange_state_autofill_dates()`, `_selection_ref_record_models()`, `action_open_ref_record()`, `action_set_active()`, `action_set_cancel()`, `action_set_returned()`
- Legacy SQL constraints (0): _none_

## `fleetone.vehicle.tracker.assignment`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_tracker**
- Source files: `models/vehicle_tracker.py`
- `_inherit` targets observed: `mail.activity.mixin`, `mail.thread`
- Fields (13): `active`, `company_id`, `date_end`, `date_start`, `device_id`, `install_location`, `installed_by_id`, `is_active_assignment`, `notes`, `reason`, `removed_by_id`, `uninstall_location`, `vehicle_id`
- Methods (5): `_check_date_range()`, `_check_single_open_assignment_per_device()`, `_check_single_open_tracker_per_vehicle()`, `_compute_is_active_assignment()`, `write()`
- Legacy SQL constraints (0): _none_

## `fleetone.vehicle.tracker.device`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_tracker**
- Source files: `models/vehicle_tracker.py`
- `_inherit` targets observed: `mail.activity.mixin`, `mail.thread`
- Fields (34): `active`, `assignment_ids`, `code`, `company_id`, `current_assignment_id`, `current_vehicle_display`, `current_vehicle_id`, `description`, `history_ids`, `imei`, `install_date`, `is_active_installation`, `last_heading`, `last_latitude`, `last_location_text`, `last_longitude`, `last_odometer`, `last_ping_datetime`, `last_speed_kph`, `model_name`, `name`, `notes`, `provider_id`, `purchase_date`, `remove_date`, `responsible_id`, `serial_number`, `sim_number`, `state`, `status`, `uninstall_date`, `vehicle_id`, `vendor_id`, `warranty_end_date`
- Methods (7): `_compute_current_assignment()`, `_compute_current_vehicle_display()`, `_compute_is_active_installation()`, `_onchange_remove_date()`, `action_retire()`, `action_set_active()`, `action_set_inactive()`
- Legacy SQL constraints (2): `imei_uniq`, `serial_uniq`

## `fleetone.vehicle.tracker.history`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_tracker**
- Source files: `models/vehicle_tracker_history.py`
- Fields (9): `company_id`, `description`, `device_id`, `display_name`, `event_date`, `event_type`, `notes`, `responsible_id`, `vehicle_id`
- Methods (1): `_compute_display_name()`
- Legacy SQL constraints (0): _none_

## `fleetone.vehicle.transmission.type`

- Decision: **MERGE_WITHOUT_LOSS**
- Final owner/treatment: **Odoo Fleet transmission**
- Source files: `models/vehicle_master.py`
- Fields (6): `active`, `code`, `company_id`, `name`, `note`, `sequence`
- Methods (0): _none_
- Legacy SQL constraints (2): `trans_type_code_uniq_company`, `trans_type_name_uniq_company`

## `fleetone.vehicle.trim`

- Decision: **DEFER_WITH_CONTRACT**
- Final owner/treatment: **future vehicle model/template enhancement if required**
- Source files: `models/vehicle_master.py`
- Fields (7): `active`, `code`, `company_id`, `engine_hint`, `model_id`, `name`, `note`
- Methods (0): _none_
- Legacy SQL constraints (2): `trim_code_uniq_company_model`, `trim_uniq_company_model`

## `fleetone.wiz.create.new.meter`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_meter**
- Source files: `wizards/wiz_create_new_meter.py`
- Fields (15): `carry_pm_schedules`, `close_old_date`, `close_old_value`, `copy_recent_readings`, `meter_id`, `meter_type`, `new_device_serial`, `new_is_primary`, `new_meter_name`, `new_sync_to_fleet_odometer`, `note`, `start_new_date`, `start_new_value`, `uom`, `vehicle_id`
- Methods (3): `_validate_cutover()`, `action_confirm()`, `default_get()`
- Legacy SQL constraints (0): _none_

## `fleetone.wiz.pm.create.update`

- Decision: **MOVE_TO_NAMED_OWNER**
- Final owner/treatment: **fleetone_pm**
- Source files: `wizards/wiz_pm_create_update.py`
- Fields (8): `allow_delete`, `fleet_vehicle_ids`, `include_inactive`, `mode`, `note`, `pm_group_id`, `start_date`, `vehicle_ids`
- Methods (8): `_copy_vals_intersection()`, `_ensure_models_exist()`, `_find_existing_schedule()`, `_get_target_units()`, `_get_template_lines()`, `_resolve_vehicle_from_fleet_vehicle()`, `action_confirm()`, `default_get()`
- Legacy SQL constraints (0): _none_

## `maintenance.equipment`

- Decision: **DEFER_WITH_CONTRACT**
- Final owner/treatment: **fleetone_workshop / fleetone_repair**
- Source files: `models/maintenance_inherit.py`
- `_inherit` targets observed: `maintenance.equipment`
- Fields (6): `fleet_vehicle_id`, `fleet_vehicle_license_plate`, `fleet_vehicle_model_name`, `fleet_vehicle_vin_sn`, `fleetone_vehicle_master_id`, `is_fleetone_vehicle_equipment`
- Methods (6): `_constrains_one_equipment_per_vehicle()`, `_constrains_vehicle_company()`, `_fleetone_sync_from_vehicle()`, `_onchange_fleet_vehicle_id()`, `create()`, `write()`
- Legacy SQL constraints (0): _none_

## `maintenance.request`

- Decision: **DEFER_WITH_CONTRACT**
- Final owner/treatment: **fleetone_workshop / fleetone_repair**
- Source files: `models/maintenance_inherit.py`
- `_inherit` targets observed: `maintenance.request`
- Fields (4): `fleet_vehicle_id`, `fleetone_origin`, `fleetone_reference`, `fleetone_vehicle_master_id`
- Methods (5): `_fleetone_get_or_create_vehicle_equipment()`, `_fleetone_sync_request_links()`, `_onchange_fleet_vehicle_id()`, `create()`, `write()`
- Legacy SQL constraints (0): _none_

## `res.partner`

- Decision: **MERGE_WITHOUT_LOSS**
- Final owner/treatment: **fleetone_vehicle reverse Unit navigation**
- Source files: `models/res_partner_inherit.py`
- `_inherit` targets observed: `res.partner`
- Fields (9): `fleetone_is_vehicle_insurer`, `fleetone_is_vehicle_lessor`, `fleetone_is_vehicle_operator`, `fleetone_is_vehicle_owner`, `fleetone_vehicle_count`, `fleetone_vehicle_insurer_ids`, `fleetone_vehicle_lessor_ids`, `fleetone_vehicle_operator_ids`, `fleetone_vehicle_owner_ids`
- Methods (2): `_compute_fleetone_vehicle_count()`, `action_view_fleetone_vehicles()`
- Legacy SQL constraints (0): _none_

## `stock.location`

- Decision: **DEFER_WITH_CONTRACT**
- Final owner/treatment: **fleetone_inventory / fleetone_transfer**
- Source files: `models/stock_inherit.py`
- `_inherit` targets observed: `stock.location`
- Fields (3): `vehicle_yard`, `vehicle_yard_code`, `vehicle_yard_manager_id`
- Methods (0): _none_
- Legacy SQL constraints (0): _none_

## `stock.lot`

- Decision: **DEFER_WITH_CONTRACT**
- Final owner/treatment: **fleetone_inventory / fleetone_transfer**
- Source files: `models/stock_inherit.py`
- `_inherit` targets observed: `stock.lot`
- Fields (2): `vehicle_id`, `vehicle_vin_sn`
- Methods (3): `_check_vehicle_unique_lot()`, `_compute_vehicle_vin_sn()`, `write()`
- Legacy SQL constraints (0): _none_

## `stock.move`

- Decision: **DEFER_WITH_CONTRACT**
- Final owner/treatment: **fleetone_inventory / fleetone_transfer**
- Source files: `models/stock_inherit.py`
- `_inherit` targets observed: `stock.move`
- Fields (1): `fleet_vehicle_id`
- Methods (0): _none_
- Legacy SQL constraints (0): _none_

## `stock.picking`

- Decision: **DEFER_WITH_CONTRACT**
- Final owner/treatment: **fleetone_inventory / fleetone_transfer**
- Source files: `models/stock_inherit.py`
- `_inherit` targets observed: `stock.picking`
- Fields (1): `fleet_vehicle_id`
- Methods (1): `action_assign_vehicle_location()`
- Legacy SQL constraints (0): _none_

## Preservation interpretation

- Vehicle-owned contracts are implemented or mapped in the corrected `fleetone_vehicle` source.
- Canonical Odoo/Base contracts are reused instead of duplicated.
- Later-domain contracts remain explicitly assigned to the published downstream owner addons.
- The corrected addon contains **zero** legacy `_sql_constraints` declarations; addon-owned SQL invariants use Odoo 19 `models.Constraint`.





