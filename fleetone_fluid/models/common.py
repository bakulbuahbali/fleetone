
# -*- coding: utf-8 -*-
"""Small shared constants for FleetOne Fluid.

The object capabilities below are intentionally process-local Python objects.
They cannot be serialized by an RPC client and are used only to distinguish
trusted owner workflows from ordinary create/write calls.
"""

_FLUID_LIFECYCLE_TOKEN = object()
_FLUID_STOCK_LINK_TOKEN = object()
_FLUID_RECOVERY_TOKEN = object()

