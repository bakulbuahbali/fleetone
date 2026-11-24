"""Browser-style x2many payloads must preserve parameter identity and ownership."""
from odoo.exceptions import ValidationError
from .common import QueryOneTestCommon


class TestQueryOneWizardParameterBinding(QueryOneTestCommon):
    def _parameter_query(self, **overrides):
        values = {
            'sql_text': 'SELECT %(batch)s AS batch',
            'parameter_ids': [(0, 0, {
                'name': 'batch', 'label': 'Batch Presentasi', 'data_type': 'string',
                'required': True, 'default_value': 'KLIEN01',
            })],
        }
        values.update(overrides)
        return self._approve(self._create_query(**values))

    def _wizard(self, query, lines=None):
        values = {'query_id': query.id}
        if lines is not None:
            values['parameter_line_ids'] = lines
        return self.env['queryone.execute.wizard'].with_user(self.admin_user).create(values)

    def test_browser_minimal_line_payload_reconstructs_metadata(self):
        query = self._parameter_query()
        wizard = self._wizard(query, [(0, 0, {
            'parameter_id': query.parameter_ids.id, 'value_char': 'KLIEN01',
        })])
        line = wizard.parameter_line_ids
        self.assertEqual(line.name, 'batch')
        self.assertEqual(line.data_type, 'string')
        self.assertEqual(line.label, 'Batch Presentasi')
        self.assertEqual(line._typed_value(), 'KLIEN01')

    def test_client_metadata_does_not_change_parameter_type(self):
        query = self._parameter_query()
        wizard = self._wizard(query, [(0, 0, {
            'parameter_id': query.parameter_ids.id, 'value_char': 'KLIEN01',
            'name': 'forged', 'data_type': 'integer', 'required': False,
        })])
        self.assertEqual(wizard.parameter_line_ids.name, 'batch')
        self.assertEqual(wizard.parameter_line_ids._typed_value(), 'KLIEN01')

    def test_missing_reference_is_friendly_error_before_sql(self):
        query = self._parameter_query()
        with self.assertRaises(ValidationError):
            self._wizard(query, [(0, 0, {'value_char': 'KLIEN01'})])

    def test_foreign_query_parameter_is_rejected(self):
        first = self._parameter_query()
        second = self._parameter_query()
        with self.assertRaises(ValidationError):
            self._wizard(first, [(0, 0, {
                'parameter_id': second.parameter_ids.id, 'value_char': 'KLIEN01',
            })])

    def test_incomplete_dialog_is_rejected_before_execution(self):
        query = self._parameter_query()
        wizard = self._wizard(query, [])
        with self.assertRaises(ValidationError):
            wizard._check_parameter_lines()

    def test_duplicate_parameter_lines_are_rejected_before_execution(self):
        query = self._parameter_query()
        wizard = self._wizard(query, [(0, 0, {
            'parameter_id': query.parameter_ids.id, 'value_char': value,
        }) for value in ('KLIEN01', 'KLIEN02')])
        with self.assertRaises(ValidationError):
            wizard._check_parameter_lines()

    def test_no_parameter_query_accepts_empty_dialog(self):
        query = self._approve(self._create_query())
        self._wizard(query, [])._check_parameter_lines()

    def test_continue_preserves_confirmation_handoff(self):
        query = self._parameter_query(require_confirmation=True)
        wizard = self._wizard(query, [(0, 0, {
            'parameter_id': query.parameter_ids.id, 'value_char': 'KLIEN01',
        })])
        action = wizard.action_continue()
        self.assertEqual(action['res_model'], 'queryone.confirm.write.wizard')
        self.assertEqual(action['context']['default_execute_wizard_id'], wizard.id)
