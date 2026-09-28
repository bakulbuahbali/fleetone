# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo.exceptions import UserError, ValidationError
from odoo.tests.common import tagged

from .common import FleetOneLicenseCertCommon


@tagged("post_install", "-at_install")
class TestFleetOneMedicalTraining(FleetOneLicenseCertCommon):
    def test_19_medical_handoff_model_is_reclaimed(self):
        medical = self.env["fleetone.driver.medical"].create({"driver_id": self.driver.id, "medical_kind": "dot_physical", "title": "DOT Physical"})
        self.assertEqual(medical.driver_id, self.driver)
        self.assertEqual(medical.employee_id, self.employee)

    def test_20_medical_result_is_action_controlled(self):
        medical = self.env["fleetone.driver.medical"].create({"driver_id": self.driver.id, "medical_kind": "drug_screen", "title": "Drug Screen"})
        with self.assertRaises(UserError):
            medical.write({"result_state": "fit"})
        medical.action_mark_fit()
        self.assertEqual(medical.result_state, "fit")

    def test_21_medical_bad_dates_are_blocked(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.driver.medical"].create({
                "driver_id": self.driver.id,
                "medical_kind": "dot_physical",
                "title": "Bad Medical",
                "issue_date": self.today,
                "expiry_date": self.today - timedelta(days=1),
            })

    def test_22_medical_documents_bridge_is_dependency_free(self):
        self.assertEqual(self.env["fleetone.driver.medical"]._fields["documents_document_id"].type, "integer")

    def test_23_training_handoff_model_is_reclaimed(self):
        training = self.env["fleetone.driver.training"].create({"driver_id": self.driver.id, "training_type": "defensive_driving", "duration_hours": 8})
        self.assertEqual(training.driver_id, self.driver)
        self.assertEqual(training.employee_id, self.employee)

    def test_24_training_state_is_action_controlled(self):
        training = self.env["fleetone.driver.training"].create({"driver_id": self.driver.id, "training_type": "safety", "duration_hours": 4})
        with self.assertRaises(UserError):
            training.write({"state": "done"})
        training.action_done()
        self.assertEqual(training.state, "done")

    def test_25_negative_training_duration_is_blocked(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.driver.training"].create({"driver_id": self.driver.id, "training_type": "safety", "duration_hours": -1})

    def test_26_training_time_bridge_is_integer_until_owner_exists(self):
        self.assertEqual(self.env["fleetone.driver.training"]._fields["time_id"].type, "integer")

    def test_27_training_time_hook_is_bounded(self):
        training = self.env["fleetone.driver.training"].create({"driver_id": self.driver.id, "training_type": "safety", "duration_hours": 1})
        self.assertIsInstance(training._time_tracker_model_loaded(), bool)

