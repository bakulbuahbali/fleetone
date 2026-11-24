

# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

from odoo import api, models


class FleetOneDriverRuleHelper(models.AbstractModel):
    """
    FleetOne Driver Rule Helper

    Tujuan:
    - Menyediakan helper domain Python untuk kebutuhan record-rule / action-domain / filter access
    - Menyatukan logika akses lintas company / department / manager / driver self-access
    - Menghindari domain XML yang terlalu rumit dan sulit dirawat

    Catatan:
    - File ini adalah util/helper, bukan model transaksi
    - Semua method dibuat defensif dan tidak mengasumsikan field tertentu selalu ada
    - Domain yang dihasilkan bisa dipakai oleh:
        * business methods
        * search wrapper
        * action domain
        * helper untuk menentukan domain_force di XML (melalui pola aman yang disesuaikan)
    """

    _name = "fleetone.driver.rule.helper"
    _description = "FleetOne Driver Rule Helper"

    # =========================================================
    # BASIC USER / EMPLOYEE / COMPANY HELPERS
    # =========================================================

    @api.model
    def _ft_rule_get_user(self):
        """Return current user."""
        return self.env.user

    @api.model
    def _ft_rule_get_company(self):
        """Return current active company."""
        return self.env.company

    @api.model
    def _ft_rule_get_company_ids(self):
        """
        Return current user's allowed company IDs.

        Fallback:
        - if company_ids is unavailable for any reason, use current company only
        """
        user = self._ft_rule_get_user()
        if user._fields.get("company_ids") and user.company_ids:
            return user.company_ids.ids
        company = self._ft_rule_get_company()
        return [company.id] if company else []

    @api.model
    def _ft_rule_get_main_company_id(self):
        """Return active company ID or False."""
        company = self._ft_rule_get_company()
        return company.id if company else False

    @api.model
    def _ft_rule_get_employee(self):
        """
        Resolve current user's hr.employee safely.

        Strategy:
        1. if user has employee_id field and it is set, use it
        2. otherwise search hr.employee by user_id
        3. return empty recordset if not found
        """
        user = self._ft_rule_get_user()
        Employee = self.env["hr.employee"]

        if user._fields.get("employee_id") and user.employee_id:
            return user.employee_id

        employee = Employee.search([("user_id", "=", user.id)], limit=1)
        return employee

    @api.model
    def _ft_rule_get_department(self):
        """
        Resolve current employee's department safely.
        """
        employee = self._ft_rule_get_employee()
        if employee and employee._fields.get("department_id") and employee.department_id:
            return employee.department_id
        return self.env["hr.department"]

    @api.model
    def _ft_rule_get_manager_employee(self):
        """
        Resolve current employee's manager safely (hr.employee.parent_id).
        """
        employee = self._ft_rule_get_employee()
        if employee and employee._fields.get("parent_id") and employee.parent_id:
            return employee.parent_id
        return self.env["hr.employee"]

    @api.model
    def _ft_rule_get_driver(self):
        """
        Resolve current user's fleetone.driver record safely.

        Strategy:
        1. Search by employee_id if employee exists
        2. Search by partner_id if user partner exists
        """
        Driver = self.env["fleetone.driver"]
        employee = self._ft_rule_get_employee()
        user = self._ft_rule_get_user()

        if employee:
            driver = Driver.search([("employee_id", "=", employee.id)], limit=1)
            if driver:
                return driver

        if user.partner_id:
            driver = Driver.search([("partner_id", "=", user.partner_id.id)], limit=1)
            if driver:
                return driver

        return self.env["fleetone.driver"]

    # =========================================================
    # GROUP / ROLE HELPERS
    # =========================================================

    @api.model
    def is_driver_user(self):
        """
        Check whether current user is in Driver User group.

        Note:
        Adjust XML IDs if your final group names differ.
        """
        return self.env.user.has_group("fleetone_driver.group_driver_user")

    @api.model
    def is_driver_manager(self):
        """
        Check whether current user is in Driver Manager group.
        """
        return self.env.user.has_group("fleetone_driver.group_driver_manager")

    @api.model
    def is_compliance_officer(self):
        """
        Check whether current user is in Compliance Officer group.
        """
        return self.env.user.has_group("fleetone_driver.group_compliance_officer")

    @api.model
    def is_system_user(self):
        """
        Check technical/system access.
        """
        return self.env.user.has_group("base.group_system")

    # =========================================================
    # SAFE PRIMITIVE DOMAINS
    # =========================================================

    @api.model
    def domain_none(self):
        """
        Always-false domain.
        Safe Odoo 19 pattern.
        """
        return [("id", "=", 0)]

    @api.model
    def domain_company(self, company_field="company_id"):
        """
        Domain for allowed companies.

        Example:
            helper.domain_company()
            -> [('company_id', 'in', [1,2])]
        """
        company_ids = self._ft_rule_get_company_ids()
        if not company_ids:
            return self.domain_none()
        return [(company_field, "in", company_ids)]

    @api.model
    def domain_main_company(self, company_field="company_id"):
        """
        Domain for current active company only.
        """
        company_id = self._ft_rule_get_main_company_id()
        if not company_id:
            return self.domain_none()
        return [(company_field, "=", company_id)]

    @api.model
    def domain_employee_self(self, employee_field="employee_id"):
        """
        Domain that restricts to current employee.
        """
        employee = self._ft_rule_get_employee()
        if not employee:
            return self.domain_none()
        return [(employee_field, "=", employee.id)]

    @api.model
    def domain_driver_self(self, driver_field="driver_id"):
        """
        Domain that restricts to current driver record.
        """
        driver = self._ft_rule_get_driver()
        if not driver:
            return self.domain_none()
        return [(driver_field, "=", driver.id)]

    @api.model
    def domain_department_self(self, department_field="department_id"):
        """
        Domain that restricts to current user's department.
        """
        department = self._ft_rule_get_department()
        if not department:
            return self.domain_none()
        return [(department_field, "=", department.id)]

    @api.model
    def domain_employee_department(self, employee_field_prefix="employee_id"):
        """
        Domain using related employee department field.

        Example output:
            [('employee_id.department_id', '=', X)]
        """
        department = self._ft_rule_get_department()
        if not department:
            return self.domain_none()

        field_name = f"{employee_field_prefix}.department_id"
        return [(field_name, "=", department.id)]

    @api.model
    def domain_employee_manager_scope(self, employee_field_prefix="employee_id"):
        """
        Domain for records owned by employees managed by current user.

        Example output:
            [('employee_id.parent_id.user_id', '=', current_user.id)]
        """
        user = self._ft_rule_get_user()
        field_name = f"{employee_field_prefix}.parent_id.user_id"
        return [(field_name, "=", user.id)]

    # =========================================================
    # DRIVER MODEL SPECIFIC DOMAINS
    # =========================================================

    @api.model
    def domain_fleetone_driver_self(self):
        """
        Domain for model fleetone.driver:
        current user only sees own driver profile.
        """
        driver = self._ft_rule_get_driver()
        if not driver:
            return self.domain_none()
        return [("id", "=", driver.id)]

    @api.model
    def domain_fleetone_driver_company(self):
        """
        Domain for fleetone.driver limited by allowed companies.
        """
        return self.domain_company(company_field="company_id")

    @api.model
    def domain_fleetone_driver_department(self):
        """
        Domain for fleetone.driver via employee department.
        """
        department = self._ft_rule_get_department()
        if not department:
            return self.domain_none()
        return [("employee_id.department_id", "=", department.id)]

    @api.model
    def domain_fleetone_driver_manager(self):
        """
        Domain for fleetone.driver visible to driver manager.

        Scope:
        - same allowed companies
        - AND (
            same department
            OR employee reports to current user
          )
        """
        company_ids = self._ft_rule_get_company_ids()
        department = self._ft_rule_get_department()
        user = self._ft_rule_get_user()

        if not company_ids:
            return self.domain_none()

        if department:
            return [
                "&",
                ("company_id", "in", company_ids),
                "|",
                ("employee_id.department_id", "=", department.id),
                ("employee_id.parent_id.user_id", "=", user.id),
            ]

        return [
            "&",
            ("company_id", "in", company_ids),
            ("employee_id.parent_id.user_id", "=", user.id),
        ]

    @api.model
    def domain_fleetone_driver_compliance(self):
        """
        Domain for compliance officer.

        Default policy:
        - all driver records in allowed companies
        """
        return self.domain_company(company_field="company_id")

    @api.model
    def get_fleetone_driver_domain(self):
        """
        Main resolver for model fleetone.driver.

        Priority:
        - system user      -> unrestricted
        - compliance       -> allowed companies
        - driver manager   -> company + dept/manager scope
        - driver user      -> self only
        - fallback         -> none
        """
        if self.is_system_user():
            return []

        if self.is_compliance_officer():
            return self.domain_fleetone_driver_compliance()

        if self.is_driver_manager():
            return self.domain_fleetone_driver_manager()

        if self.is_driver_user():
            return self.domain_fleetone_driver_self()

        return self.domain_none()

    # =========================================================
    # CHILD DRIVER MODEL DOMAINS
    # =========================================================

    @api.model
    def domain_child_model_by_driver(self, driver_field="driver_id"):
        """
        Restrict child models by current driver.

        Example for:
        - fleetone.driver.license
        - fleetone.driver.medical
        - fleetone.driver.training
        - fleetone.driver.document
        - fleetone.driver.time
        - fleetone.driver.assignment
        - fleetone.driver.violation
        """
        driver = self._ft_rule_get_driver()
        if not driver:
            return self.domain_none()
        return [(driver_field, "=", driver.id)]

    @api.model
    def domain_child_model_by_company(self, company_field="company_id"):
        """
        Restrict child models by allowed companies.
        """
        return self.domain_company(company_field=company_field)

    @api.model
    def domain_child_model_by_driver_manager(
        self,
        company_field="company_id",
        driver_field_prefix="driver_id",
    ):
        """
        Restrict child models using driver's employee department / manager chain.

        Example output:
        [
            '&',
            ('company_id', 'in', [1,2]),
            '|',
            ('driver_id.employee_id.department_id', '=', X),
            ('driver_id.employee_id.parent_id.user_id', '=', current_user.id),
        ]
        """
        company_ids = self._ft_rule_get_company_ids()
        department = self._ft_rule_get_department()
        user = self._ft_rule_get_user()

        if not company_ids:
            return self.domain_none()

        dept_field = f"{driver_field_prefix}.employee_id.department_id"
        manager_field = f"{driver_field_prefix}.employee_id.parent_id.user_id"

        if department:
            return [
                "&",
                (company_field, "in", company_ids),
                "|",
                (dept_field, "=", department.id),
                (manager_field, "=", user.id),
            ]

        return [
            "&",
            (company_field, "in", company_ids),
            (manager_field, "=", user.id),
        ]

    @api.model
    def get_child_driver_domain(
        self,
        company_field="company_id",
        driver_field="driver_id",
        driver_field_prefix="driver_id",
    ):
        """
        Generic resolver for driver child models.

        Use for models such as:
        - fleetone.driver.license
        - fleetone.driver.medical
        - fleetone.driver.training
        - fleetone.driver.document
        - fleetone.driver.time
        - fleetone.driver.assignment
        - fleetone.driver.violation
        """
        if self.is_system_user():
            return []

        if self.is_compliance_officer():
            return self.domain_child_model_by_company(company_field=company_field)

        if self.is_driver_manager():
            return self.domain_child_model_by_driver_manager(
                company_field=company_field,
                driver_field_prefix=driver_field_prefix,
            )

        if self.is_driver_user():
            return self.domain_child_model_by_driver(driver_field=driver_field)

        return self.domain_none()

    # =========================================================
    # MODEL-SPECIFIC WRAPPERS FOR READABILITY
    # =========================================================

    @api.model
    def get_driver_license_domain(self):
        return self.get_child_driver_domain(
            company_field="company_id",
            driver_field="driver_id",
            driver_field_prefix="driver_id",
        )

    @api.model
    def get_driver_medical_domain(self):
        return self.get_child_driver_domain(
            company_field="company_id",
            driver_field="driver_id",
            driver_field_prefix="driver_id",
        )

    @api.model
    def get_driver_training_domain(self):
        return self.get_child_driver_domain(
            company_field="company_id",
            driver_field="driver_id",
            driver_field_prefix="driver_id",
        )

    @api.model
    def get_driver_document_domain(self):
        return self.get_child_driver_domain(
            company_field="company_id",
            driver_field="driver_id",
            driver_field_prefix="driver_id",
        )

    @api.model
    def get_driver_time_domain(self):
        return self.get_child_driver_domain(
            company_field="company_id",
            driver_field="driver_id",
            driver_field_prefix="driver_id",
        )

    @api.model
    def get_driver_assignment_domain(self):
        return self.get_child_driver_domain(
            company_field="company_id",
            driver_field="driver_id",
            driver_field_prefix="driver_id",
        )

    @api.model
    def get_driver_violation_domain(self):
        return self.get_child_driver_domain(
            company_field="company_id",
            driver_field="driver_id",
            driver_field_prefix="driver_id",
        )

    # =========================================================
    # ACTION / SEARCH HELPER
    # =========================================================

    @api.model
    def apply_domain_to_action(self, action_vals, domain):
        """
        Convenience helper to inject domain into an act_window dict safely.

        Example:
            action = self.env["ir.actions.actions"]._for_xml_id("...")
            action = helper.apply_domain_to_action(action, helper.get_driver_license_domain())
        """
        result = dict(action_vals or {})
        result["domain"] = domain or []
        return result

    # =========================================================
    # DEBUG / INSPECTION HELPERS
    # =========================================================

    @api.model
    def explain_current_access_context(self):
        """
        Return a readable dictionary for debugging current user's access context.
        Useful during development / shell / server action debugging.
        """
        user = self._ft_rule_get_user()
        employee = self._ft_rule_get_employee()
        department = self._ft_rule_get_department()
        driver = self._ft_rule_get_driver()

        return {
            "user_id": user.id,
            "user_name": user.name,
            "company_ids": self._ft_rule_get_company_ids(),
            "employee_id": employee.id if employee else False,
            "employee_name": employee.name if employee else False,
            "department_id": department.id if department else False,
            "department_name": department.name if department else False,
            "driver_id": driver.id if driver else False,
            "driver_name": driver.name if driver else False,
            "is_driver_user": self.is_driver_user(),
            "is_driver_manager": self.is_driver_manager(),
            "is_compliance_officer": self.is_compliance_officer(),
            "is_system_user": self.is_system_user(),
        }



