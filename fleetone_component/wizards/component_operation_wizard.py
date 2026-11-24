from odoo import fields, models, _
from odoo.exceptions import UserError
from ..models.component_lifecycle_common import CAPABILITY,TOKEN_KEY,manager,scope,nonnegative,unit_snapshot


class ComponentOperation(models.TransientModel):
    _name='fleetone.component.operation.wizard'
    _description='Component Assembly and Custody Operation'
    registry_id=fields.Many2one('fleetone.component.registry',required=True)
    company_id=fields.Many2one(related='registry_id.company_id')
    operation=fields.Selection([('place','Place / Relocate'),('attach','Attach Child'),('detach','Detach Child'),('transfer','Transfer Assembly Vehicle'),('adopt','Adopt Verified History')],required=True,default='place')
    parent_id=fields.Many2one('fleetone.component.registry')
    location_id=fields.Many2one('fleetone.component.location')
    vehicle_id=fields.Many2one('fleet.vehicle')
    position_id=fields.Many2one('fleetone.component.position')
    date=fields.Date(required=True,default=fields.Date.context_today)
    reference=fields.Char(required=True)
    opening_km=fields.Float();opening_hours=fields.Float();opening_cycles=fields.Float()
    start_km=fields.Float();start_hours=fields.Float();start_cycles=fields.Float()
    installation_date=fields.Date()

    def action_confirm(self):
        self.ensure_one();r=self.registry_id;r._lock_lifecycle()
        scope(r,self.parent_id,self.location_id,self.vehicle_id,self.position_id)
        if not self.reference.strip():raise UserError(_('An evidence/reference is required.'))
        if self.date>fields.Date.context_today(self):raise UserError(_('Future-dated physical operations are not allowed.'))
        if self.operation!='adopt' and self.date!=fields.Date.context_today(self):raise UserError(_('Physical operations use current readings and must be dated today.'))
        tree=r._tree()
        if self.operation=='attach':
            p=self.parent_id
            if not p or p in tree or r.parent_id:raise UserError(_('Choose a parent outside this subtree; detach an existing parent first.'))
            if r.state not in ('in_stock','removed') or p.state not in ('in_stock','removed','installed'):
                raise UserError(_('Child must be available; parent must be available or installed.'))
            r._lifecycle_write({'parent_id':p.id,'position_id':self.position_id.id})
            self.env['fleetone.component.assembly.link'].with_context(**{TOKEN_KEY:CAPABILITY}).create({'parent_id':p.id,'child_id':r.id,'start_date':self.date,'reference':self.reference})
            if p.state=='installed':
                for child in tree:child._install_one(p.vehicle_id,self.date,0,0,self.reference)
            else:
                for child in tree:child._lifecycle_write({'current_location_id':p.current_location_id.id})
        elif self.operation=='detach':
            if not r.parent_id:raise UserError(_('This asset is not attached to a parent.'))
            link=self.env['fleetone.component.assembly.link'].search([('child_id','=',r.id),('state','=','open')])
            if len(link)!=1 or self.date<link.start_date:raise UserError(_('Assembly history/date needs review.'))
            if r.state=='installed':
                for child in tree:child._remove_one(self.date,0,0,self.reference,self.reference)
            link.with_context(**{TOKEN_KEY:CAPABILITY}).write({'state':'closed','end_date':self.date})
            r._lifecycle_write({'parent_id':False,'position_id':False})
            if not self.location_id:raise UserError(_('Select custody location after detachment.'))
            self._place(tree)
        elif self.operation=='place':
            if r.parent_id:raise UserError(_('Relocate the root assembly or detach this child first.'))
            self._place(tree)
        elif self.operation=='transfer':
            if not self.vehicle_id or r.parent_id or r.state!='installed':raise UserError(_('Select another target vehicle for an installed root assembly.'))
            if r.vehicle_id==self.vehicle_id:raise UserError(_('Target vehicle must differ.'))
            r._action_remove_component(self.date,reason=self.reference,note=self.reference)
            r._action_install_component(self.vehicle_id,self.date,note=self.reference)
        else:
            manager(self.env)
            if r.tracking_ready and (r.opening_reference or r.state not in ('draft','in_stock')):raise UserError(_('This record already has verified lifecycle tracking.'))
            if r.installation_ids:raise UserError(_('Existing ledger requires controlled investigation, not a second opening.'))
            nonnegative(self.opening_km,self.opening_hours,self.opening_cycles,self.start_km,self.start_hours,self.start_cycles)
            vals={'tracking_ready':True,'opening_km':self.opening_km,'opening_hours':self.opening_hours,'opening_cycles':self.opening_cycles,'opening_reference':self.reference}
            if r.state=='installed':
                if not self.installation_date or self.installation_date>self.date:raise UserError(_('Supply the verified original installation date.'))
                snap=unit_snapshot(self.env,r.vehicle_id)
                v={'registry_id':r.id,'vehicle_id':r.vehicle_id.id,'start_date':self.installation_date,'reference':self.reference}
                for axis in r._enabled_axes():
                    start=getattr(self,'start_'+axis)
                    if axis not in snap or start>snap[axis][0]:raise UserError(_('Opening installation baseline is not supported by the current meter.'))
                    v['start_'+axis]=start;v['source_'+axis]=snap[axis][1]
                self.env['fleetone.component.installation'].with_context(**{TOKEN_KEY:CAPABILITY}).create(v)
            r._lifecycle_write(vals)
        return {'type':'ir.actions.act_window_close'}

    def _place(self,tree):
        if not self.location_id:raise UserError(_('Select the physical custody location.'))
        if any(c.state not in ('in_stock','removed') for c in tree):raise UserError(_('Only available/removed components may be placed in warehouse/workshop/vendor custody.'))
        for child in tree:
            self.env['fleetone.component.movement'].with_context(**{TOKEN_KEY:CAPABILITY}).create({'registry_id':child.id,'date':self.date,'from_location_id':child.current_location_id.id,'to_location_id':self.location_id.id,'reference':self.reference})
            child._lifecycle_write({'current_location_id':self.location_id.id})


