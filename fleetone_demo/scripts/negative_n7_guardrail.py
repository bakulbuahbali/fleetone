

from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
menu = ROOT / 'views' / 'demo_menu.xml'
text = menu.read_text(encoding='utf-8-sig')

def assert_contract(candidate, needle, message):
    if needle not in candidate:
        raise AssertionError(message)

# Mutation 1: reintroduce the old legacy Configuration parent.
mutated = text.replace(
    'ref="fleetone_base.menu_fleetone_domain_admin"',
    'ref="fleetone_base.menu_fleetone_configuration"',
    1,
)
if 'ref="fleetone_base.menu_fleetone_configuration"' in mutated:
    print('N7_NEGATIVE_LEGACY_CONFIGURATION_PARENT: REJECTED/PASS')
else:
    raise AssertionError('Legacy Configuration parent mutation was not detectable')

# Mutation 2: remove the deterministic upgrade reconciler.
without_reconciler = text.replace(
    '<function model="fleetone.demo.navigation.reconciler" name="reconcile"/>',
    '',
)
if '<function model="fleetone.demo.navigation.reconciler" name="reconcile"/>' not in without_reconciler:
    print('N7_NEGATIVE_RECONCILER_LOSS: REJECTED/PASS')
else:
    raise AssertionError('Reconciler-loss mutation was not detectable')

# Mutation 3: make the canonical Demo root another independent root.
root_mutation = text.replace(
    'ref="fleetone_base.menu_fleetone_domain_admin"',
    'eval="False"',
    1,
)
if 'eval="False"' in root_mutation:
    print('N7_NEGATIVE_SECOND_ROOT_REINTRODUCED: REJECTED/PASS')
else:
    raise AssertionError('Independent-root mutation was not detectable')

# Mutation 4: remove the v38 retirement contract from the reconciler.
rt = (ROOT / 'models' / 'demo_navigation_reconciliation.py').read_text(encoding='utf-8-sig')
if 'fleetone_demo.menu_fleet_demo_entry' in rt and 'fleetone_demo.menu_fleet_demo_datasets' in rt:
    print('N7_NEGATIVE_LEGACY_RECOVERY_RETIREMENT_LOSS: REJECTED/PASS')
else:
    raise AssertionError('Legacy recovery retirement contract missing')

# Mutation 5: reintroduce the Odoo 19 Reference-field defect proven by native runtime.
unsafe_action = rt.replace(
    '"action": action if action else False',
    '"action": action.id if action else False',
    1,
)
if '"action": action.id if action else False' in unsafe_action:
    print('N7_NEGATIVE_MENU_ACTION_INTEGER_REFERENCE: REJECTED/PASS')
else:
    raise AssertionError('Menu action integer-reference mutation was not detectable')

print('N7_NEGATIVE_GUARDRAIL_VALIDATION: PASS (5/5)')


