import hashlib, json
from datetime import timedelta
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from .common import internal_context, require_operator, require_manager
class FleetOneAIService(models.AbstractModel):
    _name="fleetone.ai.service"; _description="FleetOne Predictive Analytics Service"
    @api.model
    def _internal_token(self):
        from .common import _AI_INTERNAL_TOKEN
        return _AI_INTERNAL_TOKEN
    @api.model
    def _production_model(self, company):
        model=self.env["fleetone.ai.model.profile"].search([("company_id","=",company.id),("state","=","production")],limit=1)
        if not model: raise UserError(_("No Production AI Model is configured for this company."))
        return model
    @api.model
    def _feature_assert_searchable_domain(self, model_name, domain):
        """Fail closed before ORM SQL when a feature domain uses a live-only field.

        Stored fields and computed fields with an explicit search adapter are safe
        for ORM domains.  Live computed fields without ``store``/``search`` must be
        evaluated only after a bounded search on deterministic stored fields.
        """
        if model_name not in self.env:
            return False
        Model = self.env[model_name]
        for leaf in domain:
            if not isinstance(leaf, (tuple, list)) or len(leaf) < 3:
                continue
            field_name = str(leaf[0]).split(".", 1)[0]
            field = Model._fields.get(field_name)
            if not field:
                raise ValidationError(_(
                    "AI feature source %(model)s has no field %(field)s.",
                    model=model_name, field=field_name,
                ))
            if not field.store and not getattr(field, "search", None):
                raise ValidationError(_(
                    "AI feature source %(model)s.%(field)s is live/non-stored and cannot be used in an SQL domain. "
                    "Use bounded live evaluation instead.",
                    model=model_name, field=field_name,
                ))
        return True

    @api.model
    def _feature_count_searchable(self, model_name, domain):
        if model_name not in self.env:
            return 0
        self._feature_assert_searchable_domain(model_name, domain)
        return self.env[model_name].sudo().search_count(domain)

    @api.model
    def _feature_count_live(self, model_name, base_domain, predicate):
        """Evaluate live/computed feature state only on a bounded deterministic set."""
        if model_name not in self.env:
            return 0
        self._feature_assert_searchable_domain(model_name, base_domain)
        records = self.env[model_name].sudo().search(base_domain)
        return len(records.filtered(predicate))

    @api.model
    def _feature_sum_searchable(self, model_name, domain, field_name):
        if model_name not in self.env:
            return 0.0
        self._feature_assert_searchable_domain(model_name, domain)
        Model = self.env[model_name]
        if field_name not in Model._fields:
            return 0.0
        return sum(Model.sudo().search(domain).mapped(field_name))

    @api.model
    def build_feature_snapshot(self, vehicle, window_days=90):
        vehicle.ensure_one(); company=vehicle.company_id or self.env.company
        cutoff=fields.Datetime.now()-timedelta(days=window_days)
        base=[("vehicle_id","=",vehicle.id)]
        count=self._feature_count_searchable
        sum_field=self._feature_sum_searchable
        live_count=self._feature_count_live
        features={
            "repair_open_count":count("fleetone.repair.order",base+[("state","not in",("closed","cancelled"))]),
            "repair_waiting_count":count("fleetone.repair.order",base+[("state","in",("waiting_parts","waiting_vendor"))]),
            "repair_cost":sum_field("fleetone.repair.order",base+[("open_date",">=",cutoff)],"total_amount"),
            "pm_overdue_count":count("fleetone.vehicle.pm.schedule",base+[("due_status","=","overdue")]),
            "fuel_anomaly_count":count("fleetone.fuel.ticket",base+[("transaction_date",">=",cutoff),("anomaly","=",True)]),
            "fuel_error_count":count("fleetone.fuel.ticket",base+[("transaction_date",">=",cutoff),("validation_state","=","error")]),
            "fluid_error_count":count("fleetone.fluid.ticket",base+[("transaction_date",">=",cutoff),("validation_state","=","error")]),
            "meter_error_count":count("fleetone.vehicle.meter.line",base+[("date",">=",cutoff),("validation_state","=","error")]),
            "tire_warning_count":live_count("fleetone.tire",base,lambda record: record.condition_state == "warning"),
            "tire_replace_count":live_count("fleetone.tire",base,lambda record: record.condition_state == "replace"),
            "trip_overdue_count":live_count("fleetone.trip",base,lambda record: bool(record.is_overdue)),
            "open_alert_count":count("fleetone.alert.event",base+[("state","in",("open","acknowledged"))]),
            "critical_alert_count":count("fleetone.alert.event",base+[("state","in",("open","acknowledged")),("severity","=","critical")]),
            "integration_failed_count":count("fleetone.integration.event",[("company_id","=",company.id),("source_model","=","fleet.vehicle"),("source_res_id","=",vehicle.id),("state","in",("failed","dead_letter"))]),
            "mobile_failed_sync_count":count("fleetone.mobile.sync",[("company_id","=",company.id),("source_model","=","fleet.vehicle"),("source_res_id","=",vehicle.id),("state","in",("failed","dead_letter"))]),
            "component_count":count("fleetone.component.registry",base+[("state","=","installed")]),
        }
        tracker=self.env["fleetone.tracker.unit"].sudo().search([("vehicle_id","=",vehicle.id)],limit=1) if "fleetone.tracker.unit" in self.env else False
        features["tracker_duration_hours"]=tracker.current_duration_hours if tracker else 0.0
        features["tracker_status"]=tracker.status if tracker else False
        raw=json.dumps(features,sort_keys=True,default=str); digest=hashlib.sha256((f"{company.id}:{vehicle.id}:{window_days}:"+raw).encode()).hexdigest()
        Snapshot = self.env["fleetone.ai.feature.snapshot"].sudo().with_company(company)
        existing = Snapshot.search([("company_id", "=", company.id), ("vehicle_id", "=", vehicle.id), ("feature_hash", "=", digest)], limit=1)
        if existing:
            return existing
        vals={"name":self.env["ir.sequence"].next_by_code("fleetone.ai.feature.snapshot") or "AIFEA","company_id":company.id,"vehicle_id":vehicle.id,"window_days":window_days,"currency_id":company.currency_id.id,"raw_feature_json":raw,"feature_hash":digest,**features}
        return self.env["fleetone.ai.feature.snapshot"].with_context(**internal_context()).create(vals)
    @api.model
    def _score_values(self, model, f):
        factors=[
            ("repair_open_count",f.repair_open_count,model.weight_repair,_('Open repair orders')),
            ("repair_waiting_count",f.repair_waiting_count,model.weight_repair*0.8,_('Waiting repair orders')),
            ("pm_overdue_count",f.pm_overdue_count,model.weight_pm,_('Overdue PM')),
            ("fuel_anomaly_count",f.fuel_anomaly_count,model.weight_fuel,_('Fuel anomalies')),
            ("fuel_error_count",f.fuel_error_count,model.weight_fuel,_('Fuel validation errors')),
            ("fluid_error_count",f.fluid_error_count,model.weight_fluid,_('Fluid validation errors')),
            ("meter_error_count",f.meter_error_count,model.weight_meter,_('Meter errors')),
            ("tire_warning_count",f.tire_warning_count,model.weight_tire*0.5,_('Tire warnings')),
            ("tire_replace_count",f.tire_replace_count,model.weight_tire,_('Tires requiring replacement')),
            ("trip_overdue_count",f.trip_overdue_count,model.weight_trip,_('Overdue trips')),
            ("critical_alert_count",f.critical_alert_count,model.weight_alert,_('Critical alerts')),
            ("integration_failed_count",f.integration_failed_count,model.weight_integration,_('Integration failures')),
            ("mobile_failed_sync_count",f.mobile_failed_sync_count,model.weight_mobile,_('Mobile sync failures')),
            ("tracker_duration_hours",max(f.tracker_duration_hours-168.0,0.0)/168.0,model.weight_tracker,_('Extended tracker duration')),
        ]
        ex=[]; total=0.0
        for key,value,weight,label in factors:
            contribution=min(float(value),5.0)*float(weight); total+=contribution
            if contribution>0: ex.append((key,label,float(value),float(weight),contribution))
        score=max(0.0,min(total,100.0)); band='critical' if score>=model.critical_threshold else ('warning' if score>=model.warning_threshold else 'low')
        eta=max(1,int(90-(score*0.8))) if band!='low' else 0
        confidence=min(0.95,0.55+min(len(ex),8)*0.05)
        rec=_("Schedule immediate maintenance review and inspect top contributing evidence.") if band=='critical' else (_("Plan targeted inspection for the contributing risk signals.") if band=='warning' else _("No immediate predictive intervention; continue normal monitoring."))
        return score,band,eta,confidence,rec,sorted(ex,key=lambda x:x[4],reverse=True)
    @api.model
    def score_vehicle(self, vehicle, model=None, scoring_run=None):
        vehicle.ensure_one(); model=model or self._production_model(vehicle.company_id or self.env.company); feature=self.build_feature_snapshot(vehicle,model.window_days)
        score,band,eta,conf,rec,ex=self._score_values(model,feature)
        old=self.env["fleetone.ai.prediction"].sudo().search([("vehicle_id","=",vehicle.id),("model_id","=",model.id),("state","=","active")])
        if old: old.with_context(**internal_context()).write({"state":"superseded"})
        pred=self.env["fleetone.ai.prediction"].with_context(**internal_context()).create({"name":self.env["ir.sequence"].next_by_code("fleetone.ai.prediction") or "AIPRED","company_id":vehicle.company_id.id,"vehicle_id":vehicle.id,"tracker_unit_id":self.env["fleetone.tracker.unit"].sudo().search([("vehicle_id","=",vehicle.id)],limit=1).id,"model_id":model.id,"feature_snapshot_id":feature.id,"scoring_run_id":scoring_run.id if scoring_run else False,"risk_score":score,"risk_band":band,"failure_eta_days":eta,"confidence":conf,"recommendation":rec})
        for key,label,value,weight,contribution in ex:
            self.env["fleetone.ai.explanation"].with_context(**internal_context()).create({"prediction_id":pred.id,"feature_name":key,"feature_label":label,"feature_value":value,"weight":weight,"contribution":contribution,"explanation":_("%(label)s contributes %(points).1f risk points.",label=label,points=contribution)})
        return pred
    @api.model
    def run_scoring(self, company, vehicles=None, model=None):
        require_operator(self.env); model=model or self._production_model(company); vehicles=vehicles or self.env["fleet.vehicle"].search([("company_id","=",company.id),("fleetone_unit_id","!=",False)])
        run=self.env["fleetone.ai.scoring.run"].with_context(**internal_context()).create({"name":self.env["ir.sequence"].next_by_code("fleetone.ai.scoring.run") or "AISCORE","company_id":company.id,"model_id":model.id,"state":"running","started_at":fields.Datetime.now(),"requested_by_id":self.env.user.id,"vehicle_count":len(vehicles)})
        counts={"prediction_count":0,"warning_count":0,"critical_count":0}
        try:
            for v in vehicles:
                p=self.score_vehicle(v,model,run);counts["prediction_count"]+=1;counts["warning_count"]+=p.risk_band=='warning';counts["critical_count"]+=p.risk_band=='critical'
            run.with_context(**internal_context()).write({**counts,"state":"done","finished_at":fields.Datetime.now()})
        except Exception as exc:
            run.with_context(**internal_context()).write({**counts,"state":"error","finished_at":fields.Datetime.now(),"error_message":str(exc)}); raise
        return run
    @api.model
    def create_dataset(self, company, snapshots, date_from=False, date_to=False):
        raw='|'.join(str(x) for x in sorted(snapshots.ids)); digest=hashlib.sha256(f"{company.id}:{raw}".encode()).hexdigest()
        return self.env["fleetone.ai.dataset"].with_context(**internal_context()).create({"name":self.env["ir.sequence"].next_by_code("fleetone.ai.dataset") or "AIDATA","company_id":company.id,"generated_by_id":self.env.user.id,"date_from":date_from,"date_to":date_to,"snapshot_ids":[(6,0,snapshots.ids)],"data_hash":digest})
    @api.model
    def calibrate_model(self, model, dataset):
        require_manager(self.env); run=self.env["fleetone.ai.training.run"].with_context(**internal_context()).create({"name":self.env["ir.sequence"].next_by_code("fleetone.ai.training.run") or "AITRAIN","company_id":model.company_id.id,"model_id":model.id,"dataset_id":dataset.id,"state":"running","started_at":fields.Datetime.now(),"requested_by_id":self.env.user.id})
        scores=[self._score_values(model,f)[0] for f in dataset.snapshot_ids]; mean=sum(scores)/len(scores) if scores else 0.0
        run.with_context(**internal_context()).write({"state":"done","finished_at":fields.Datetime.now(),"sample_count":len(scores),"mean_risk":mean,"high_risk_count":sum(s>=model.warning_threshold for s in scores),"critical_risk_count":sum(s>=model.critical_threshold for s in scores),"parameter_json":json.dumps({"algorithm":model.algorithm,"window_days":model.window_days})})
        return run
    @api.model
    def forecast_vehicle(self, vehicle, forecast_type, history_days=90, horizon_days=30):
        require_operator(self.env); cutoff=fields.Datetime.now()-timedelta(days=history_days); hist=0.0; unit=''
        if forecast_type=='fuel_quantity': hist=sum(self.env['fleetone.fuel.ticket'].sudo().search([('vehicle_id','=',vehicle.id),('transaction_date','>=',cutoff),('state','=','posted')]).mapped('quantity'));unit='fuel units'
        elif forecast_type=='fuel_cost': hist=sum(self.env['fleetone.fuel.ticket'].sudo().search([('vehicle_id','=',vehicle.id),('transaction_date','>=',cutoff),('state','=','posted')]).mapped('total_cost'));unit=vehicle.company_id.currency_id.name
        elif forecast_type=='repair_cost': hist=sum(self.env['fleetone.repair.order'].sudo().search([('vehicle_id','=',vehicle.id),('open_date','>=',cutoff)]).mapped('total_amount'));unit=vehicle.company_id.currency_id.name
        else: hist=float(self.env['fleetone.repair.order'].sudo().search_count([('vehicle_id','=',vehicle.id),('open_date','>=',cutoff),('state','not in',('closed','cancelled'))]));unit='days'
        pred=(hist/max(history_days,1))*horizon_days; return self.env['fleetone.ai.forecast'].with_context(**internal_context()).create({'name':self.env['ir.sequence'].next_by_code('fleetone.ai.forecast') or 'AIFC','company_id':vehicle.company_id.id,'vehicle_id':vehicle.id,'forecast_type':forecast_type,'history_days':history_days,'horizon_days':horizon_days,'historical_value':hist,'predicted_value':pred,'low_value':pred*0.8,'high_value':pred*1.2,'unit_label':unit,'confidence':0.65,'note':_('Transparent rolling-average baseline; not a hidden black-box model.')})
    @api.model
    def monitor_models(self):
        now=fields.Datetime.now(); Model=self.env['fleetone.ai.model.profile'].sudo(); Prediction=self.env['fleetone.ai.prediction'].sudo(); Feature=self.env['fleetone.ai.feature.snapshot'].sudo()
        for m in Model.search([('state','=','production')]):
            recent=Prediction.search([('model_id','=',m.id),('scored_at','>=',now-timedelta(days=30))]); critical=len(recent.filtered(lambda p:p.risk_band=='critical')); rate=(critical/len(recent)) if recent else 0.0; latest=Feature.search([('company_id','=',m.company_id.id)],order='snapshot_at desc',limit=1); fresh=((now-latest.snapshot_at).total_seconds()/3600) if latest else 9999.0; drift=min(1.0,rate*0.7+(0.3 if fresh>48 else 0)); state='critical' if drift>=0.75 else ('attention' if drift>=0.4 else 'healthy')
            self.env['fleetone.ai.monitoring'].with_context(**internal_context()).create({'name':f"MON-{m.code}-{fields.Date.today()}",'company_id':m.company_id.id,'model_id':m.id,'state':state,'recent_prediction_count':len(recent),'critical_rate':rate,'feature_freshness_hours':fresh,'drift_score':drift,'message':_('Monitoring combines recent critical-rate and feature freshness; review when Attention/Critical.')})
        return True
    @api.model
    def _cron_score_production_models(self):
        enabled=self.env['ir.config_parameter'].sudo().get_param('fleetone_ai.auto_score','True')
        if str(enabled).lower() not in ('true','1','yes'):return True
        for m in self.env['fleetone.ai.model.profile'].sudo().search([('state','=','production')]):
            # Cron uses technical authority only for producing immutable evidence; source ownership is read-only.
            self.sudo().run_scoring(m.company_id,model=m)
        return True
    @api.model
    def _cron_monitor_models(self): return self.sudo().monitor_models()
