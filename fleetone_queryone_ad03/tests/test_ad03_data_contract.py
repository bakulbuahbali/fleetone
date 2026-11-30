"""Offline contract checks, executable without an Odoo installation.

python3 -m unittest discover -s fleetone_queryone_ad03/tests -v
"""
import ast
from collections import Counter
from pathlib import Path
import unittest
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]


def load_records():
    tree = ast.parse((ROOT / "models" / "ad03_handler.py").read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "UNITS" for t in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError("UNITS not defined")


class DataContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_records()

    def test_exactly_eight(self):
        self.assertEqual(len(self.rows), 8)

    def test_unique_ids_plates_and_12_char_max(self):
        units = [r[0] for r in self.rows]
        plates = [r[1] for r in self.rows]
        self.assertEqual(len(units), len(set(units)))
        self.assertEqual(len(plates), len(set(plates)))
        self.assertTrue(all(1 <= len(unit) <= 12 for unit in units))

    def test_lifecycle_mix(self):
        self.assertEqual(Counter(r[10] for r in self.rows), {"active": 6, "out_of_service": 1, "draft": 1})

    def test_required_ids(self):
        self.assertEqual([r[0] for r in self.rows], [
            "FO-TRK-001", "FO-TRK-002", "FO-TRK-003", "FO-TRK-004",
            "FO-VAN-005", "FO-PKP-006", "FO-TRL-007", "FO-EQP-008",
        ])

    def test_demo_xml_is_draft_and_reset_disabled(self):
        root = etree.parse(str(ROOT / "data" / "queryone_ad03_scenario.xml"))
        queries = root.xpath('//record[@model="queryone.query"]')
        scenarios = root.xpath('//record[@model="queryone.scenario"]')
        self.assertEqual(len(queries), 1)
        self.assertEqual(len(scenarios), 1)
        self.assertEqual(scenarios[0].xpath('./field[@name="allow_reset"]/@eval'), ["False"])
        self.assertEqual(queries[0].xpath('./field[@name="allow_production"]/@eval'), ["False"])
        self.assertEqual(queries[0].xpath('./field[@name="handler_code"]/text()'),
                         ["fleetone.ad03.vehicle_seed_v1"])


if __name__ == "__main__":
    unittest.main()
