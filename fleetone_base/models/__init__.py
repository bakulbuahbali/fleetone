
# -*- coding: utf-8 -*-
"""
FleetOne Base - models package initializer
Addon  : fleetone_base
Target : Odoo 19 CE

File ini mengatur urutan import seluruh model Python di dalam folder `models`
untuk modul `fleetone_base`.

Struktur yang kita pakai:

- mixins/
    * base_mixin.py       → FleetOneCompanyMixin, FleetOneMasterCodeMixin,
                            FleetOneDateRangeMixin, FleetOnePDFDocumentMixin
    * sequence_mixin.py   → FleetOneSequenceMixin, FleetOneLineSequenceMixin
    * stage_mixin.py      → FleetOneStageDefinitionMixin,
                            FleetOneStageTrackingMixin
    * audit_mixin.py      → FleetOneAuditMixin, FleetOneAuditLog

- res_config_settings.py  → Pengaturan global FleetOne (buffer PM, fuel/MPG,
                            meter jump, RO defaults, sequence refs, dsb.)
- res_company_inherit.py  → Inherit res.company untuk label UDF Unit,
                            default master (dept/location/cost/PM group),
                            default RO note, report header/footer, dsb.
- res_partner_inherit.py  → Inherit res.partner untuk peran Fleet vendor /
                            customer (parts, repair, fuel, tire, service),
                            Terms/PriceLevel/TaxCode FleetOne, dsb.
- fleet_vehicle_inherit.py→ Inherit fleet.vehicle sebagai Unit Master FleetOne:
                            Unit ID, class, status, dept/location, PM group,
                            fuel & meters, acquisition/disposal, insurance,
                            UDF, hook ke repair/documents, dll.

Modul-modul lain (fleetone_vehicle, fleetone_pm, fleetone_repair, dst.)
akan membangun di atas fondasi ini.
"""

# Mixin inti yang dipakai lintas 40 addon FleetOne
from . import mixins
from . import mail_thread_mixin
# Konfigurasi global & integrasi ke core Odoo
from . import res_config_settings
from . import res_company_inherit
from . import res_partner_inherit

from . import fleetone_class_code
from . import fleetone_unit_status
from . import fleetone_department
from . import fleetone_location
from . import fleetone_pm_group
from . import fleetone_cost_code
from . import fleetone_tax_code
from . import fleetone_terms_code
from . import fleetone_price_level
from . import fleetone_highway_tax_code
from . import fleetone_highway_tax_monthly_rate

# Integrasi ke modul resmi 'fleet' (Unit Master FleetOne)
from . import fleet_vehicle_inherit

# Jika nanti kita menambahkan master code di fleetone_base, import akan ditambah di sini, misalnya:

