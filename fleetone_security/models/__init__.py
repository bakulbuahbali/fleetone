
# -*- coding: utf-8 -*-
"""FleetOne Security model registration.

The import order is deliberate: audit infrastructure and role models are
registered before models that consume them. Backend guards are loaded last so
method-level authorization wraps the preserved business behavior.
"""

from . import security_audit_log
from . import security_role
from . import security_role_line
from . import security_access_review
from . import res_users_inherit
from . import res_company_inherit
from . import res_partner_inherit
from . import fleet_inherit_security
from . import backend_guards

