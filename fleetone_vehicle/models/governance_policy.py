"""Pure policy shared by ORM and standalone regression tests."""
import re

STAGES = [('new_request', 'New Request'), ('to_order', 'To Order'),
          ('ordered', 'Ordered'), ('registered', 'Register'),
          ('downgraded', 'Downgraded'), ('reserve', 'Reserve'),
          ('waiting_list', 'Waiting List')]
STAGE_TRANSITIONS = {
    'new_request': {'to_order', 'waiting_list'},
    'waiting_list': {'new_request', 'to_order'},
    'to_order': {'ordered', 'waiting_list'},
    'ordered': {'registered'},
    'registered': {'reserve', 'downgraded'},
    'reserve': {'registered', 'downgraded'},
    'downgraded': {'reserve', 'registered'},
}
LIFECYCLE_TRANSITIONS = {
    'draft': {'active'},
    'active': {'out_of_service', 'retired'},
    'out_of_service': {'active', 'retired', 'sold'},
    'retired': {'active', 'sold'},
    'sold': set(),
}

def plate_key(value):
    return re.sub(r'\s+', '', value or '').upper()


def transition_allowed(source, target, kind='lifecycle', correction=False):
    if source == target:
        return False
    if kind == 'lifecycle':
        return target in LIFECYCLE_TRANSITIONS.get(source, set())
    return bool(target and (correction or target in STAGE_TRANSITIONS.get(source, set())))


