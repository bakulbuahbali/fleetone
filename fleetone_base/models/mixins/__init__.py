
# -*- coding: utf-8 -*-
# File: models/mixins/__init__.py
# Addon: fleetone_base
# Target: Odoo 19 CE
#
# Paket mixin inti untuk seluruh ekosistem FleetOne (40 addon):
# - base_mixin.py
#     * FleetOneCompanyMixin
#     * FleetOneMasterCodeMixin
#     * FleetOneDateRangeMixin
#     * FleetOnePDFDocumentMixin
#
# - sequence_mixin.py
#     * FleetOneSequenceMixin
#     * FleetOneLineSequenceMixin
#
# - stage_mixin.py
#     * FleetOneStageDefinitionMixin
#     * FleetOneStageTrackingMixin
#
# - audit_mixin.py
#     * FleetOneAuditMixin
#     * FleetOneAuditLog (model log terpusat)
#
# Semua addon domain FleetOne (vehicle, pm, repair, fluid, meter, inventory,
# contract, insurance, compliance, alerts, reporting, dsb.) akan mewarisi
# salah satu atau beberapa mixin ini untuk menjaga konsistensi perilaku
# (master code, sequence, stage, audit) di seluruh platform.

from . import base_mixin
from . import sequence_mixin
from . import stage_mixin
from . import audit_mixin

# (Jika nanti ada mixin tambahan, cukup tambahkan di sini, misalnya:)
# from . import kpi_mixin
# from . import geolocation_mixin
