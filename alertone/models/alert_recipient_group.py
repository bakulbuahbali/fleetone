from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class AlertOneRecipientGroup(models.Model):
    _name = 'alertone.recipient.group'
    _description = 'AlertOne Recipient Group'
    _order = 'sequence, name, id'
    _check_company_auto = True


    @api.model
    def _default_notification_channels(self):
        channels = self.env['alertone.channel']
        for xmlid in ('alertone.channel_in_app', 'alertone.channel_popup'):
            channel = self.env.ref(xmlid, raise_if_not_found=False)
            if channel and channel.active:
                channels |= channel
        return channels.ids

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        'res.company',
        default=lambda self: self.env.company,
        index=True,
        help='Leave empty for a global recipient group.',
    )
    manager_user_id = fields.Many2one(
        'res.users',
        string='Manager',
        domain="[('share', '=', False)]",
        check_company=True,
    )
    member_partner_ids = fields.Many2many(
        'res.partner',
        'alertone_recipient_group_partner_rel',
        'group_id',
        'partner_id',
        string='Members',
        help='Contacts who will receive notifications when this group is selected.',
    )
    default_channel_ids = fields.Many2many(
        'alertone.channel',
        'alertone_recipient_group_channel_rel',
        'group_id',
        'channel_id',
        string='Default Channels',
        default=_default_notification_channels,
    )
    member_count = fields.Integer(compute='_compute_member_count')
    description = fields.Text()

    _code_company_unique = models.Constraint(
        'UNIQUE(code, company_id)',
        'Recipient Group code must be unique per company.',
    )


    @api.constrains('code', 'company_id')
    def _check_code_company_unique_with_global(self):
        for rec in self:
            domain = [('code', '=', rec.code), ('id', '!=', rec.id)]
            if rec.company_id:
                domain.append(('company_id', '=', rec.company_id.id))
            else:
                domain.append(('company_id', '=', False))
            if self.search_count(domain):
                raise ValidationError(_('Recipient Group code must be unique per company, including global groups.'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code'):
                vals['code'] = vals['code'].strip().upper()
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        if vals.get('code'):
            vals['code'] = vals['code'].strip().upper()
        return super().write(vals)

    @api.depends('member_partner_ids')
    def _compute_member_count(self):
        for rec in self:
            rec.member_count = len(rec.member_partner_ids)
