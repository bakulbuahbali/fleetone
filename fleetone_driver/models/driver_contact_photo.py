"""Readonly Contact photo; the URL tracks Contact content, not Driver write_date."""
from hashlib import sha256
from urllib.parse import urlencode

from odoo import api, fields, models
from odoo.exceptions import AccessError, MissingError


def _contact_photo_values(partner):
    """Read only the selected Contact under the caller's normal access rights."""
    if not partner:
        return False, False
    try:
        photo = partner.with_context(
            bin_size=False, bin_size_image_1920=False,
        ).image_1920
        if not photo:
            return False, False
        if not isinstance(partner.id, int) or partner.id <= 0:
            return photo, False
        content = photo.encode('ascii') if isinstance(photo, str) else bytes(photo)
        token = sha256(content).hexdigest()
        image_url = '/web/image/res.partner/%s/image_1920?%s' % (
            partner.id, urlencode({'unique': token}),
        )
        return photo, image_url
    except (AccessError, MissingError):
        return False, False


class FleetOneDriverContactPhoto(models.Model):
    _inherit = 'fleetone.driver'

    # Retain V1's field so old stored views remain valid while the addon upgrades.
    contact_image_1920 = fields.Image(
        string='Contact Photo', compute='_compute_contact_image',
        compute_sudo=False, store=False, attachment=False, readonly=True,
        copy=False, max_width=1920, max_height=1920,
        help='Readonly photo from the Contact selected on this Driver.',
    )
    contact_photo_url = fields.Char(
        string='Contact Photo', compute='_compute_contact_image',
        compute_sudo=False, store=False, readonly=True, copy=False,
        help='Selected Contact photo URL with a fingerprint of its image content.',
    )

    @api.depends('partner_id', 'partner_id.image_1920')
    @api.depends_context('uid', 'company')
    def _compute_contact_image(self):
        for driver in self:
            driver.contact_image_1920, driver.contact_photo_url = _contact_photo_values(driver.partner_id)

    @api.model
    def get_contact_photo_preview(self, partner_id):
        """Refresh a selected Contact's photo when a cached Driver form reopens.

        This is a read-only preview: no link, assignment or photo is written.
        Driver model access and normal Contact record rules remain in force.
        """
        self.check_access('read')
        if type(partner_id) is not int or partner_id <= 0:
            return False
        partner = self.env['res.partner'].browse(partner_id)
        return _contact_photo_values(partner)[1]
