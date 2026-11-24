from odoo import _, models
from odoo.exceptions import UserError


class QueryOneSqlExecutor(models.AbstractModel):
    """Narrow SQL execution boundary.

    Query text itself is administrator/manager-authored dynamic SQL, so the Odoo
    ``SQL`` literal wrapper cannot magically make that code trusted. QueryOne
    therefore combines privileged authorship, approval, structural validation,
    environment policy, bind parameters, timeouts, savepoints, and audit.
    """

    _name = "queryone.sql.executor"
    _description = "QueryOne SQL Executor"

    def _execute(self, query, parameters, limits, *, preview=False):
        query.ensure_one()
        if preview and query.operation_type != "select":
            raise UserError(
                _(
                    "QueryOne does not claim automatic dry-run safety for raw SQL writes. "
                    "Use ORM preview or execute in a disposable demo/test database."
                )
            )

        self.env.flush_all()
        self._apply_local_timeouts(limits)

        cursor = self.env.cr
        if parameters:
            cursor.execute(query.sql_text, parameters)
        else:
            cursor.execute(query.sql_text)

        if query.operation_type == "select":
            rows = cursor.fetchmany(limits["max_rows"] + 1)
            truncated = len(rows) > limits["max_rows"]
            if truncated:
                rows = rows[: limits["max_rows"]]
            columns = []
            for item in cursor.description or []:
                columns.append({
                    "name": item.name if hasattr(item, "name") else item[0],
                    "type_code": str(item.type_code if hasattr(item, "type_code") else item[1]),
                })
            return {
                "affected_rows": 0,
                "row_count": len(rows),
                "truncated": truncated,
                "columns": columns,
                "rows": rows,
                "message": _("SELECT completed successfully."),
                "provenance": [],
            }

        affected = max(cursor.rowcount or 0, 0)
        if affected > limits["max_rows"]:
            raise UserError(
                _(
                    "SQL write affected %(affected)s rows, exceeding the policy limit of %(limit)s. "
                    "The operation was rolled back."
                )
                % {"affected": affected, "limit": limits["max_rows"]}
            )

        # Raw SQL bypasses ORM cache management. We flush before the statement and
        # invalidate afterwards so subsequent ORM reads in this request do not rely
        # on stale cached values.
        self.env.invalidate_all()
        return {
            "affected_rows": affected,
            "row_count": 0,
            "truncated": False,
            "columns": [],
            "rows": [],
            "message": _("SQL write completed successfully; %(count)s row(s) affected.") % {"count": affected},
            "provenance": [],
        }

    def _apply_local_timeouts(self, limits):
        # PostgreSQL set_config(..., true) applies the setting transaction-locally.
        self.env.cr.execute(
            "SELECT set_config('statement_timeout', %s, true), set_config('lock_timeout', %s, true)",
            (f"{int(limits['timeout_ms'])}ms", f"{int(limits['lock_timeout_ms'])}ms"),
        )
