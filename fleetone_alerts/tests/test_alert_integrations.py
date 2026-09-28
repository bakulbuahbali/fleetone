# -*- coding: utf-8 -*-
from .common import AlertsCase


class TestAlertIntegrations(AlertsCase):
    def test_01_tracker_history_bridge_fields(self):
        Model=self.env['fleetone.tracker.history']
        for field in ('alerts_bridge_enabled','alert_candidate_state','alert_candidate_note'):
            self.assertIn(field,Model._fields)

    def test_02_tracker_history_bridge_methods(self):
        Model=self.env['fleetone.tracker.history']
        for method in ('_compute_alert_candidate_state','_compute_alert_candidate_note','_prepare_alert_bridge_payload'):
            self.assertTrue(hasattr(Model,method))

    def test_03_tracker_unit_bridge_method(self):
        self.assertTrue(hasattr(self.env['fleetone.tracker.unit'],'_prepare_alerts_bridge_payload'))

    def test_04_tracker_unit_alert_navigation(self):
        self.assertTrue(hasattr(self.env['fleetone.tracker.unit'],'action_open_fleetone_alerts'))

    def test_05_vehicle_alert_navigation(self):
        Vehicle=self.env['fleet.vehicle']; self.assertIn('fleetone_alert_count',Vehicle._fields); self.assertTrue(hasattr(Vehicle,'action_open_fleetone_alerts'))

    def test_06_driver_alert_navigation(self):
        Driver=self.env['fleetone.driver']; self.assertIn('fleetone_alert_count',Driver._fields); self.assertTrue(hasattr(Driver,'action_open_fleetone_alerts'))

    def test_07_compliance_task_alert_navigation(self):
        Task=self.env['fleetone.compliance.task']; self.assertIn('fleetone_alert_count',Task._fields); self.assertTrue(hasattr(Task,'action_open_fleetone_alerts'))

    def test_08_insurance_policy_alert_navigation(self):
        Policy=self.env['fleetone.insurance.policy']; self.assertIn('fleetone_alert_count',Policy._fields); self.assertTrue(hasattr(Policy,'action_open_fleetone_alerts'))

    def test_09_contract_alert_navigation(self):
        Contract=self.env['fleetone.contract']; self.assertIn('fleetone_alert_count',Contract._fields); self.assertTrue(hasattr(Contract,'action_open_fleetone_alerts'))

    def test_10_repair_alert_navigation(self):
        Repair=self.env['fleetone.repair.order']; self.assertIn('fleetone_alert_count',Repair._fields); self.assertTrue(hasattr(Repair,'action_open_fleetone_alerts'))

    def test_11_later_reporting_model_not_owned(self):
        self.assertNotEqual(self.env['fleetone.alert.event']._name,'fleetone.reporting')

    def test_12_alert_source_type_contract_count(self):
        Rule=self.env['fleetone.alert.rule']; self.assertGreaterEqual(len(dict(Rule._fields['source_type'].selection)),22)

    def test_13_compliance_certification_alert_navigation(self):
        Certification = self.env["fleetone.compliance.certification"]
        self.assertIn("fleetone_alert_count", Certification._fields)
        self.assertTrue(hasattr(Certification, "action_open_fleetone_alerts"))

    def test_14_compliance_certification_fixed_adapter(self):
        Rule = self.env["fleetone.alert.rule"]
        selection = dict(Rule._fields["source_type"].selection)
        self.assertIn("compliance_certification", selection)

    def test_15_compliance_certification_predecessor_fields(self):
        Certification = self.env["fleetone.compliance.certification"]
        for field_name in ("certificate_number", "date_end", "state", "is_expired"):
            self.assertIn(field_name, Certification._fields)


