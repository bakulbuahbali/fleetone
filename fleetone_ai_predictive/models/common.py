from odoo import _
from odoo.exceptions import AccessError
_AI_INTERNAL_TOKEN = object()
_CTX = "_fleetone_ai_internal_token"
def internal_context(): return {_CTX: _AI_INTERNAL_TOKEN}
def is_internal(env): return env.context.get(_CTX) is _AI_INTERNAL_TOKEN
def require_viewer(env):
    if not env.is_superuser() and not env.user.has_group("fleetone_ai_predictive.group_ai_viewer"):
        raise AccessError(_("AI Predictive Viewer access is required."))
    return True
def require_operator(env):
    if not env.is_superuser() and not env.user.has_group("fleetone_ai_predictive.group_ai_operator"):
        raise AccessError(_("AI Predictive Operator access is required."))
    return True
def require_model_manager(env):
    if env.is_superuser() or env.user.has_group("fleetone_ai_predictive.group_ai_model_manager") or env.user.has_group("fleetone_ai_predictive.group_ai_manager"):
        return True
    raise AccessError(_("AI Model Manager access is required."))

def require_manager(env):
    if not env.is_superuser() and not env.user.has_group("fleetone_ai_predictive.group_ai_manager"):
        raise AccessError(_("AI Predictive Manager access is required."))
    return True
def source_action(model, res_id, title):
    return {"type":"ir.actions.act_window","name":title,"res_model":model,"res_id":res_id,"view_mode":"form","target":"current"} if model and res_id else False
