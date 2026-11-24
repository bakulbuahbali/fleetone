"""Installation records must supply every required field lacking an ORM default."""
import copy
import json
from pathlib import Path
import unittest
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = json.loads((ROOT / 'tests/install_field_contracts.json').read_text())


def missing_fields(tree):
    errors = []
    for rec in tree.xpath('//record'):
        model = rec.get('model')
        if model not in CONTRACTS:
            continue
        supplied = {f.get('name'): f for f in rec.findall('field')}
        for name, meta in CONTRACTS[model].items():
            if not meta['required'] or meta['has_default']:
                continue
            field = supplied.get(name)
            if field is None or (not field.get('ref') and not field.get('eval') and not (field.text or '').strip()):
                errors.append((rec.get('id'), model, name))
    return errors


class InstallationContractTests(unittest.TestCase):
    def setUp(self):
        self.tree = etree.parse(str(ROOT / 'data/queries.xml'))

    def test_every_installation_record_satisfies_required_fields(self):
        self.assertEqual(missing_fields(self.tree), [])

    def test_regression_missing_category_code_is_detected(self):
        rec = self.tree.xpath('//record[@id="presentation_category"]')[0]
        rec.remove(rec.xpath('./field[@name="code"]')[0])
        self.assertIn(('presentation_category', 'queryone.query.category', 'code'), missing_fields(self.tree))

    def test_missing_query_name_is_detected(self):
        rec = self.tree.xpath('//record[@id="query_foundation"]')[0]
        rec.remove(rec.xpath('./field[@name="name"]')[0])
        self.assertIn(('query_foundation', 'queryone.query', 'name'), missing_fields(self.tree))

    def test_missing_parameter_label_is_detected(self):
        rec = self.tree.xpath('//record[@id="parameter_foundation_batch"]')[0]
        rec.remove(rec.xpath('./field[@name="label"]')[0])
        self.assertIn(('parameter_foundation_batch', 'queryone.query.parameter', 'label'), missing_fields(self.tree))

    def test_all_query_codes_are_distinct(self):
        codes = self.tree.xpath('//record[@model="queryone.query"]/field[@name="code"]/text()')
        self.assertEqual(len(codes), 14)
        self.assertEqual(len(codes), len(set(codes)))

    def test_category_code_is_nonempty_and_explicit(self):
        values = self.tree.xpath('//record[@id="presentation_category"]/field[@name="code"]/text()')
        self.assertEqual(values, ['FLEETONE_PRESENTATION_REMINDERS'])


if __name__ == '__main__':
    unittest.main()
