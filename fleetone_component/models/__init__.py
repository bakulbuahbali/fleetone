# -*- coding: utf-8 -*-

from . import component_category
from . import assembly_code
from . import component_brand
from . import component_model
from . import component_warranty
from . import component_template
from . import component_registry
from . import component_event
from . import component_meter
from . import component_attachment

# Standard Odoo and completed-predecessor bridges.
from . import stock_move_inherit
from . import maintenance_request_inherit
from . import fleet_vehicle_inherit
from . import res_config_settings

# Ownership transferred from the corrected fleetone_vehicle addon.
from . import vehicle_component_compat

# Enterprise hardening overrides are deliberately imported last.
from . import component_registry_enterprise
from . import component_event_enterprise
from . import component_meter_enterprise
from . import integration_enterprise
from . import fleet_vehicle_component_enterprise



from . import component_definition_lifecycle
from . import component_asset_lifecycle
from . import component_service_lifecycle


