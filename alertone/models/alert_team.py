from odoo import api, fields, models


class AlertOneTeam(models.Model):
    _name = 'alertone.team'
    _description = 'AlertOne Team'
    _order = 'name, id'
    _check_company_auto = True

    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        'res.company',
        default=lambda self: self.env.company,
        index=True,
    )
    manager_id = fields.Many2one(
        'res.users',
        string='Manager',
        domain="[('share', '=', False)]",
        check_company=True,
    )
    member_ids = fields.Many2many(
        'res.users',
        'alertone_team_user_rel',
        'team_id',
        'user_id',
        string='Members',
        domain="[('share', '=', False)]",
    )
    member_count = fields.Integer(compute='_compute_member_count')
    description = fields.Text()

    @api.depends('member_ids')
    def _compute_member_count(self):
        for rec in self:
            rec.member_count = len(rec.member_ids)
