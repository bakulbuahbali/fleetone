"""Session-authenticated phone checklist; all mutations use owner model services."""
import re
from odoo import http, _
from odoo.http import request
from odoo.exceptions import AccessError, ValidationError
from ..models.common import require_mobile_user
from .mobile_api import _same_origin_guard
from odoo.addons.fleetone_trip.models.common import internal_context, require_trip_user

class InspectionMobile(http.Controller):
    def _guard(self, company_id=False):
        _same_origin_guard(); require_mobile_user(request.env); require_trip_user(request.env)
        if company_id:
            company_id = int(company_id)
            if company_id not in request.env.user.company_ids.ids:
                raise AccessError(_('Company is not allowed for this login.'))
            request.update_context(allowed_company_ids=[company_id])

    @http.route('/fleetone/mobile/inspection/bootstrap',type='jsonrpc',auth='user',methods=['POST'])
    def bootstrap(self, company_id=False):
        self._guard(company_id)
        trips = request.env['fleetone.trip'].search([('state','not in',['completed','cancelled']),('company_id','=',request.env.company.id)],limit=100,order='id desc')
        return {'user_id':request.env.user.id,'company_id':request.env.company.id,
            'companies':[{'id':c.id,'name':c.name} for c in request.env.user.company_ids],
            'trips':[{'id':r.id,'name':r.display_name,'vehicle':r.vehicle_id.display_name} for r in trips]}

    @http.route('/fleetone/mobile/inspection/load',type='jsonrpc',auth='user',methods=['POST'])
    def load(self, trip_id, inspection_type, company_id=False):
        self._guard(company_id)
        if inspection_type not in ('pretrip','posttrip'):
            raise ValidationError(_('Unsupported inspection type.'))
        trip = request.env['fleetone.trip'].browse(int(trip_id)).exists(); trip.check_access('write')
        if not trip or trip.company_id != request.env.company or trip.state in ('completed','cancelled'):
            raise AccessError(_('Trip is unavailable in the active company.'))
        trip.vehicle_id._fleetone_lock_identity()
        Inspection = request.env['fleetone.trip.inspection']
        inspection = Inspection.search([('trip_id','=',trip.id),('inspection_type','=',inspection_type),('state','=','draft')],limit=1,order='id desc')
        if not inspection:
            inspection = Inspection.create({'trip_id':trip.id,'inspection_type':inspection_type})
        if not inspection.template_id or not inspection.line_ids:
            raise ValidationError(_('Configure an applicable inspection template first.'))
        return {'id':inspection.id,'name':inspection.name,'user_id':request.env.user.id,
            'company_id':request.env.company.id,'trip':trip.display_name,
            'lines':[{'id':l.id,'name':l.name,'result':l.result,'comment':l.comment or '',
                'critical':l.di_critical,'photo_required':l.di_photo_on_fail,
                'allow_na':l.di_allow_na,'measurement':l.di_measurement,
                'min':l.di_min,'max':l.di_max,'unit':l.di_unit or '',
                'value':l.di_value,'value_entered':l.di_value_entered} for l in inspection.line_ids]}

    @http.route('/fleetone/mobile/inspection/post',type='jsonrpc',auth='user',methods=['POST'])
    def post(self, inspection_id, submission_key, user_id, company_id, lines, confirmed=False):
        self._guard(company_id)
        if int(user_id) != request.env.user.id or int(company_id) != request.env.company.id:
            raise AccessError(_('This offline inspection belongs to another login or active company.'))
        if not re.fullmatch(r'[a-zA-Z0-9-]{16,80}',submission_key or ''):
            raise ValidationError(_('Invalid inspection submission identifier.'))
        inspection = request.env['fleetone.trip.inspection'].browse(int(inspection_id)).exists()
        inspection.check_access('write')
        if not inspection or inspection.company_id != request.env.company:
            raise AccessError(_('Inspection is unavailable in this company.'))
        inspection.vehicle_id._fleetone_lock_identity()
        request.env.cr.execute('SELECT id FROM fleetone_trip_inspection WHERE id=%s FOR UPDATE',(inspection.id,))
        inspection.invalidate_recordset()
        if inspection.state == 'posted':
            if inspection.di_submission_key != submission_key:
                raise ValidationError(_('Inspection already posted by another submission. Reload its history.'))
            return {'id':inspection.id,'name':inspection.name,'state':'posted','reused':True}
        if not isinstance(lines,list) or len(lines) > 200:
            raise ValidationError(_('Invalid checklist payload.'))
        ids = [int(v['id']) for v in lines]
        if len(set(ids)) != len(ids) or set(ids) != set(inspection.line_ids.ids):
            raise ValidationError(_('Submit the complete original checklist without duplicates.'))
        photos_total = 0
        for incoming in lines:
            line = inspection.line_ids.filtered(lambda l:l.id == int(incoming['id']))
            line.write({'result':incoming.get('result'),'comment':incoming.get('comment') or '',
                'di_value':float(incoming.get('value') or 0),'di_value_entered':bool(incoming.get('value_entered'))})
            photos = incoming.get('photos') or []
            if not isinstance(photos,list) or len(photos) > 5:
                raise ValidationError(_('At most five new photos per item.'))
            for photo in photos:
                photos_total += len(photo.get('image') or '')
                if photos_total > 16*1024*1024:
                    raise ValidationError(_('Photo payload exceeds 16 MB. Reduce photo sizes.'))
                request.env['fleetone.inspection.photo'].create({'line_id':line.id,
                    'name':str(photo.get('name') or 'Phone photo')[:120],'image':photo.get('image')})
        inspection.write({'di_confirmed':bool(confirmed)})
        inspection.with_context(**internal_context()).write({'di_submission_key':submission_key})
        inspection.action_post()
        return {'id':inspection.id,'name':inspection.name,'state':inspection.state,'passed':inspection.passed}
