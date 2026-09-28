

# -*- coding: utf-8 -*-
"""Controlled multi-company scope for Demo generation and acceptance operations.

Generation may enroll the current user into the newly-created Demo Company using
normal Odoo security. Later Validate/Reset/Rebuild operations never silently
change Allowed Companies membership; they rebind the request explicitly to the
Dataset Demo Company while preserving the Dataset control company in
``allowed_company_ids``.  Keeping both companies is required because FleetOne
Demo controller/registry record rules are control-company based, while Stock and
other owner records are Demo-company based.
"""
from odoo import api, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneDemoCompanyScope(models.AbstractModel):
    _name = "fleetone.demo.company.scope"
    _description = "FleetOne Demo Controlled Company Scope"

    @api.model
    def _current_user_record(self):
        # Environment.user is sudoed in Odoo. Always use a normal res.users
        # record when evaluating or changing allowed companies.
        return self.env["res.users"].browse(self.env.uid)

    @api.model
    def _establish_company_scope(self, company, *, enroll_if_missing=False):
        """Generation-time company rebinding retained from the proven Quick path."""
        company.ensure_one()
        user = self._current_user_record()
        if company.id not in user.company_ids.ids:
            if not enroll_if_missing:
                raise AccessError(
                    _(
                        "FleetOne Demo Company %(company)s is not in the current user's "
                        "Allowed Companies. Re-run generation as an authorized System "
                        "Administrator or explicitly grant that company before Validate/Reset/Rebuild.",
                        company=company.display_name,
                    )
                )
            try:
                user.write({"company_ids": [(4, company.id)]})
            except AccessError as exc:
                raise AccessError(
                    _(
                        "FleetOne Demo created company %(company)s, but the current "
                        "generation user cannot add that company to their own Allowed "
                        "Companies through standard Odoo security. Run Demo generation "
                        "as a System Administrator; FleetOne Demo will not sudo-bypass "
                        "this security boundary.",
                        company=company.display_name,
                    )
                ) from exc

        scoped = self.with_company(company)
        # Force validation of allowed_company_ids before any company-bound
        # business record is read, validated, reset or rebuilt.
        if scoped.env.company != company or company.id not in scoped.env.companies.ids:
            raise ValidationError(
                _(
                    "FleetOne Demo could not establish the controlled company scope "
                    "for %(company)s.",
                    company=company.display_name,
                )
            )
        return scoped

    @api.model
    def _dataset_allowed_company_ids(self, dataset):
        """Return deterministic least-privilege companies for Dataset RPCs.

        The Demo company must be first so owner-company defaults/record rules use
        it as ``env.company``. The control company must remain enabled because
        FleetOne Demo controller/registry rules are anchored to
        ``control_company_id``. Existing enabled companies are retained only when
        the user is already authorized for them. No company membership is added.
        """
        dataset.ensure_one()
        if not dataset.demo_company_id:
            raise ValidationError(_("Dataset has no Demo Company to activate."))

        user = self._current_user_record()
        authorized = set(user.company_ids.ids)
        demo_id = dataset.demo_company_id.id
        control_id = dataset.control_company_id.id if dataset.control_company_id else False
        required = [cid for cid in (demo_id, control_id) if cid]
        missing = [cid for cid in required if cid not in authorized]
        if missing:
            names = self.env["res.company"].browse(missing).mapped("display_name")
            raise AccessError(
                _(
                    "FleetOne Demo Dataset requires both its Demo Company and control "
                    "company in the current user's Allowed Companies. Missing: %s",
                    ", ".join(names) or ", ".join(map(str, missing)),
                )
            )

        current = self.env.context.get("allowed_company_ids") or []
        ordered = []
        for company_id in required + [cid for cid in current if cid in authorized]:
            if company_id and company_id not in ordered:
                ordered.append(company_id)
        return ordered

    @api.model
    def activate_for_generation(self, company):
        company.ensure_one()
        self.env["fleetone.demo.safety"].require_generation_authority()
        return self._establish_company_scope(company, enroll_if_missing=True)

    @api.model
    def activate_for_dataset(self, dataset):
        """Rebind an existing Dataset to an explicit dual-company context.

        Validate/Reset Preview/Reset/Rebuild may be launched while the web client
        is still displaying only the control company.  The server-side operation
        therefore establishes ``allowed_company_ids`` explicitly as
        ``[demo_company, control_company, ...already-enabled-authorized]`` before
        touching Foundation/Stock/owner records.  This is normal Odoo context
        scoping, not sudo and not role escalation.
        """
        dataset.ensure_one()
        self.env["fleetone.demo.safety"].require_control_authority()
        allowed_company_ids = self._dataset_allowed_company_ids(dataset)
        demo_company = dataset.demo_company_id
        control_company = dataset.control_company_id

        scoped = self.with_context(allowed_company_ids=allowed_company_ids).with_company(demo_company)
        if scoped.env.company != demo_company:
            raise ValidationError(_("FleetOne Demo could not activate the Dataset Demo Company."))
        if demo_company.id not in scoped.env.companies.ids:
            raise ValidationError(_("FleetOne Demo Company is not enabled in the scoped environment."))
        if control_company and control_company.id not in scoped.env.companies.ids:
            raise ValidationError(_("FleetOne Demo control company is not enabled in the scoped environment."))
        return scoped

    @api.model
    def action_context_for_dataset(self, dataset, extra=None):
        """Return RPC-safe action context preserving Demo + control companies.

        Modal wizard actions trigger new HTTP/RPC calls.  A scoped recordset alone
        does not change the browser's company context, so every destructive-path
        action carries this context explicitly across the RPC boundary.
        """
        scope = self.activate_for_dataset(dataset)
        context = dict(scope.env.context)
        context["allowed_company_ids"] = list(scope.env.context.get("allowed_company_ids") or [])
        if extra:
            context.update(extra)
        return context


