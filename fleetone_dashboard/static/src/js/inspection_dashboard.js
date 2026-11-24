/** @odoo-module **/
import { Component, onWillStart, useState } from '@odoo/owl';
import { registry } from '@web/core/registry';
import { useService } from '@web/core/utils/hooks';
class InspectionDashboard extends Component {
    static template = 'fleetone_dashboard.InspectionDashboard';
    static props = ['*'];
    setup() {
        this.orm=useService('orm'); this.action=useService('action');
        this.state=useState({values:{},error:'',busy:false,from:'',to:''});
        onWillStart(()=>this.refresh());
    }
    async refresh() {
        this.state.busy=true; this.state.error='';
        try { this.state.values=await this.orm.call('fleetone.inspection.analysis','get_di_summary',[],{date_from:this.state.from||false,date_to:this.state.to||false}); }
        catch(e) { this.state.error=e.message || 'Tidak dapat memuat analisis inspeksi.'; }
        finally { this.state.busy=false; }
    }
    openFacts() { this.action.doAction('fleetone_reporting.action_di_analysis'); }
}
registry.category('actions').add('fleetone_inspection_dashboard',InspectionDashboard);

