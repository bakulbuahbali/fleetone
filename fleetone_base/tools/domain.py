"""Pure domain helpers shared by FleetOne computed field searches."""


def boolean_domain(operator, value, positive_domain):
    """Handle both direct callers and Odoo 19's in/not-in Boolean normalization.

    Unsupported comparisons return NotImplemented for the ORM to negotiate.
    No database scan or privilege escalation is needed to negate a domain.
    """
    if operator in ("=", "!="):
        if not isinstance(value, bool):
            return NotImplemented
        values = {value}
    elif operator in ("in", "not in"):
        if not isinstance(value, (list, tuple, set, frozenset)):
            return NotImplemented
        if any(not isinstance(item, bool) for item in value):
            return NotImplemented
        values = set(value)
    else:
        return NotImplemented
    if operator in ("!=", "not in"):
        values = {False, True} - values
    if not values:
        return [("id", "in", [])]
    if len(values) == 2:
        return []
    positive = list(positive_domain)
    return positive if True in values else ["!"] + positive
