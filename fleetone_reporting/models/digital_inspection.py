"""Read-only inspection facts; company-scoped, with separate denominators."""
from odoo import api, fields, models, tools, _
from odoo.exceptions import ValidationError

class InspectionReport(models.Model):
    _name = 'fleetone.inspection.analysis'
    _description = 'Digital Inspection Analysis'
    _auto = False
    _rec_name = 'name'
    _order = 'report_date desc,id desc'
    name = fields.Char(readonly=True)
    company_id = fields.Many2one('res.company',readonly=True)
    vehicle_id = fields.Many2one('fleet.vehicle',readonly=True)
    report_date = fields.Date(readonly=True,string='Fact Date (UTC)')
    fact_type = fields.Selection([('inspection','Inspection'),('obligation','Obligation'),('finding','Finding')],readonly=True)
    inspection_id = fields.Many2one('fleetone.trip.inspection',readonly=True)
    task_id = fields.Many2one('fleetone.inspection.task',readonly=True)
    finding_id = fields.Many2one('fleetone.vehicle.tickler',readonly=True)
    inspected = fields.Integer(readonly=True)
    failed = fields.Integer(readonly=True)
    expected = fields.Integer(readonly=True)
    pending = fields.Integer(readonly=True)
    overdue = fields.Integer(readonly=True)
    critical_open = fields.Integer(readonly=True)
    finding_open = fields.Integer(readonly=True)
    resolution_hours = fields.Float(readonly=True,aggregator='avg')

    def init(self):
        tools.drop_view_if_exists(self.env.cr,self._table)
        self.env.cr.execute('''CREATE VIEW fleetone_inspection_analysis AS
          SELECT i.id*3 AS id,i.name,i.company_id,i.vehicle_id,
            i.inspection_datetime::date AS report_date,'inspection'::varchar AS fact_type,
            i.id AS inspection_id,NULL::integer AS task_id,NULL::integer AS finding_id,
            1 AS inspected,CASE WHEN i.passed THEN 0 ELSE 1 END AS failed,
            0 AS expected,0 AS pending,0 AS overdue,0 AS critical_open,0 AS finding_open,
            NULL::double precision AS resolution_hours
          FROM fleetone_trip_inspection i WHERE i.state='posted'
          UNION ALL
          SELECT t.id*3+1,t.name,t.company_id,t.vehicle_id,t.due_at::date,'obligation',
            t.inspection_id,t.id,NULL::integer,0,0,1,
            CASE WHEN t.state='pending' THEN 1 ELSE 0 END,
            CASE WHEN t.state='pending' AND t.due_at < timezone('UTC',now()) THEN 1 ELSE 0 END,
            0,0,NULL::double precision
          FROM fleetone_inspection_task t
          UNION ALL
          SELECT f.id*3+2,f.name,f.company_id,f.vehicle_id,f.create_date::date,'finding',
            f.trip_inspection_id,NULL::integer,f.id,0,0,0,0,0,
            CASE WHEN f.di_critical AND f.di_status NOT IN ('verified','not_required') THEN 1 ELSE 0 END,
            CASE WHEN f.di_status NOT IN ('verified','not_required') THEN 1 ELSE 0 END,
            CASE WHEN f.di_status IN ('verified','not_required') THEN f.di_resolution_hours ELSE NULL END
          FROM fleetone_vehicle_tickler f WHERE f.di_finding
        ''')

    @api.model
    def get_di_summary(self, date_from=False, date_to=False):
        self.check_access('read')
        domain = [('company_id','in',self.env.companies.ids)]
        start = fields.Date.to_date(date_from) if date_from else False
        end = fields.Date.to_date(date_to) if date_to else fields.Date.context_today(self)
        if start and start > end:
            raise ValidationError(_('Start date must not exceed end date.'))
        if start: domain.append(('report_date','>=',start))
        domain.append(('report_date','<=',end))
        # ORM applies record rules even though underlying facts are a SQL view.
        def total(field):
            result = self._read_group(domain,[],[field+':sum'])
            return (result[0][0] or 0) if result else 0
        expected,pending = total('expected'),total('pending')
        return {'inspected':total('inspected'),'failed':total('failed'),
            'expected':expected,'pending':pending,'overdue':total('overdue'),
            'critical_open':total('critical_open'),'finding_open':total('finding_open'),
            'completion_percent':round((expected-pending)*100/expected,1) if expected else None}

    def action_open_source(self):
        self.ensure_one(); self.check_access('read')
        record = self.inspection_id if self.fact_type == 'inspection' else self.task_id if self.fact_type == 'obligation' else self.finding_id
        record.check_access('read')
        return {'type':'ir.actions.act_window','res_model':record._name,'res_id':record.id,'view_mode':'form'}
