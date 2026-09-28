
# -*- coding: utf-8 -*-
"""Private workflow capabilities for FleetOne Inventory Transfer.

The tokens are Python objects, not strings. They can be passed by trusted
in-process owner methods but cannot be forged by JSON/RPC payloads. ACLs and
record rules remain the primary authorization boundary.
"""

_TRANSFER_INTERNAL_TOKEN = object()
_TRANSFER_LINE_INTERNAL_TOKEN = object()
_TRANSFER_STOCK_LINK_TOKEN = object()

