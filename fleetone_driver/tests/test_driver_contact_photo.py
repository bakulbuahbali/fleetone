"""Registry/ORM checks for the Odoo test runner on a development database."""
import base64
from io import BytesIO
from PIL import Image
from lxml import etree
from odoo.tests.common import TransactionCase, tagged


def photo(color):
    stream=BytesIO()
    Image.new('RGB',(4,6),color).save(stream,format='PNG')
    return base64.b64encode(stream.getvalue())


@tagged('post_install', '-at_install')
class TestDriverContactPhoto(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.contact=cls.env['res.partner'].create({'name':'Photo Test Contact','image_1920':photo('blue')})
        cls.driver=cls.env['fleetone.driver'].create({'name':'Photo Test Driver','partner_id':cls.contact.id})

    def test_photo_change_does_not_need_driver_write(self):
        first=self.driver.contact_photo_url
        driver_date=self.driver.write_date
        self.assertIn('/res.partner/%s/image_1920?' % self.contact.id,first)
        self.assertEqual(self.driver.contact_image_1920,self.contact.image_1920)
        self.contact.write({'image_1920':photo('red')})
        self.assertEqual(self.driver.write_date,driver_date)
        self.assertNotEqual(self.driver.contact_photo_url,first)
        self.assertEqual(self.driver.get_contact_photo_preview(self.contact.id),self.driver.contact_photo_url)

    def test_photo_deletion_contact_switch_and_unlink(self):
        self.contact.write({'image_1920':False})
        self.assertFalse(self.driver.contact_image_1920)
        self.assertFalse(self.driver.contact_photo_url)
        self.assertFalse(self.driver.get_contact_photo_preview(self.contact.id))
        other=self.env['res.partner'].create({'name':'Other Photo Contact','image_1920':photo('green')})
        self.driver.write({'partner_id':other.id})
        self.assertIn('/res.partner/%s/' % other.id,self.driver.contact_photo_url)
        self.driver.write({'partner_id':False})
        self.assertFalse(self.driver.contact_photo_url)

    def test_form_header_and_upgrade_field_contract(self):
        root=etree.fromstring(self.driver.get_view(view_type='form')['arch'].encode())
        header=root.xpath('//div[@name="fleetone_driver_photo_header"]')[0]
        self.assertEqual([child.get('name') for child in header],['fleetone_driver_header_photo','fleetone_driver_header_identity'])
        frame=header.xpath('./div[@name="fleetone_driver_header_photo"]')[0]
        self.assertEqual(frame.get('invisible'),'not partner_id')
        image=frame.xpath('./field[@name="contact_photo_url"]')[0]
        self.assertEqual(image.get('widget'),'fleetone_contact_photo')
        self.assertEqual(image.get('readonly'),'1')
        identity=header.xpath('./div[@name="fleetone_driver_header_identity"]')[0]
        self.assertTrue(identity.xpath('.//field[@name="name"]'))
        self.assertTrue(identity.xpath('.//field[@name="code"]'))
        for name in ('contact_image_1920','contact_photo_url'):
            field=self.driver._fields[name]
            self.assertFalse(field.store)
            self.assertFalse(field.compute_sudo)
