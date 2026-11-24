import json
import re

from odoo import _, models
from odoo.exceptions import ValidationError


_SQL_DML = {"SELECT", "INSERT", "UPDATE", "DELETE"}
_SQL_FORBIDDEN = {
    "ALTER",
    "CALL",
    "CLUSTER",
    "COPY",
    "CREATE",
    "DO",
    "DROP",
    "GRANT",
    "LISTEN",
    "NOTIFY",
    "REASSIGN",
    "REFRESH",
    "REINDEX",
    "RESET",
    "REVOKE",
    "SECURITY",
    "SET",
    "TRUNCATE",
    "UNLISTEN",
    "VACUUM",
}
_DOLLAR_QUOTE_RE = re.compile(r"\$(?:[A-Za-z_][A-Za-z0-9_]*)?\$")
_NAMED_PLACEHOLDER_RE = re.compile(r"%\(([A-Za-z_][A-Za-z0-9_]*)\)s")
_POSITIONAL_PLACEHOLDER_RE = re.compile(r"(?<!%)%s")
_SQL_SELECT_SIDE_EFFECT_TOKENS = {
    # Sequence mutation.
    "NEXTVAL",
    "SETVAL",
    # Backend/session control.
    "PG_TERMINATE_BACKEND",
    "PG_CANCEL_BACKEND",
    "PG_RELOAD_CONF",
    "PG_ROTATE_LOGFILE",
    "PG_SWITCH_WAL",
    "PG_CREATE_RESTORE_POINT",
    "SET_CONFIG",
    # Explicit advisory locking.
    "PG_ADVISORY_LOCK",
    "PG_ADVISORY_LOCK_SHARED",
    "PG_ADVISORY_XACT_LOCK",
    "PG_ADVISORY_XACT_LOCK_SHARED",
    "PG_TRY_ADVISORY_LOCK",
    "PG_TRY_ADVISORY_LOCK_SHARED",
    "PG_TRY_ADVISORY_XACT_LOCK",
    "PG_TRY_ADVISORY_XACT_LOCK_SHARED",
    # Server-side large-object filesystem helpers.
    "LO_IMPORT",
    "LO_EXPORT",
}


def _split_sql_statements(sql_text):
    """Split SQL at real statement terminators, ignoring quoted/commented semicolons.

    This is intentionally a conservative scanner, not a PostgreSQL parser. QueryOne
    uses it as one layer in a deny-by-default pipeline; it never claims semantic
    equivalence with PostgreSQL's full grammar.
    """
    statements = []
    buffer = []
    index = 0
    state = "normal"
    dollar_tag = None
    block_depth = 0

    while index < len(sql_text):
        char = sql_text[index]
        nxt = sql_text[index + 1] if index + 1 < len(sql_text) else ""

        if state == "single":
            buffer.append(char)
            if char == "'":
                if nxt == "'":
                    buffer.append(nxt)
                    index += 2
                    continue
                state = "normal"
            index += 1
            continue

        if state == "double":
            buffer.append(char)
            if char == '"':
                if nxt == '"':
                    buffer.append(nxt)
                    index += 2
                    continue
                state = "normal"
            index += 1
            continue

        if state == "line_comment":
            buffer.append(char)
            if char == "\n":
                state = "normal"
            index += 1
            continue

        if state == "block_comment":
            buffer.append(char)
            if char == "/" and nxt == "*":
                buffer.append(nxt)
                block_depth += 1
                index += 2
                continue
            if char == "*" and nxt == "/":
                buffer.append(nxt)
                block_depth -= 1
                index += 2
                if block_depth <= 0:
                    state = "normal"
                continue
            index += 1
            continue

        if state == "dollar":
            if sql_text.startswith(dollar_tag, index):
                buffer.append(dollar_tag)
                index += len(dollar_tag)
                state = "normal"
                dollar_tag = None
            else:
                buffer.append(char)
                index += 1
            continue

        if char == "'":
            state = "single"
            buffer.append(char)
            index += 1
            continue
        if char == '"':
            state = "double"
            buffer.append(char)
            index += 1
            continue
        if char == "-" and nxt == "-":
            state = "line_comment"
            buffer.extend([char, nxt])
            index += 2
            continue
        if char == "/" and nxt == "*":
            state = "block_comment"
            block_depth = 1
            buffer.extend([char, nxt])
            index += 2
            continue
        if char == "$":
            match = _DOLLAR_QUOTE_RE.match(sql_text, index)
            if match:
                dollar_tag = match.group(0)
                state = "dollar"
                buffer.append(dollar_tag)
                index += len(dollar_tag)
                continue
        if char == ";":
            statements.append("".join(buffer).strip())
            buffer = []
            index += 1
            continue

        buffer.append(char)
        index += 1

    if state in {"single", "double", "block_comment", "dollar"}:
        raise ValidationError(_("SQL contains an unterminated quote or comment."))

    tail = "".join(buffer).strip()
    if tail:
        statements.append(tail)
    return statements


def _sql_tokens(sql_text):
    """Return uppercase keyword-like tokens with parenthesis depth, excluding data literals/comments."""
    tokens = []
    index = 0
    depth = 0
    state = "normal"
    dollar_tag = None
    block_depth = 0

    while index < len(sql_text):
        char = sql_text[index]
        nxt = sql_text[index + 1] if index + 1 < len(sql_text) else ""

        if state == "single":
            if char == "'":
                if nxt == "'":
                    index += 2
                    continue
                state = "normal"
            index += 1
            continue
        if state == "double":
            if char == '"':
                if nxt == '"':
                    index += 2
                    continue
                state = "normal"
            index += 1
            continue
        if state == "line_comment":
            if char == "\n":
                state = "normal"
            index += 1
            continue
        if state == "block_comment":
            if char == "/" and nxt == "*":
                block_depth += 1
                index += 2
                continue
            if char == "*" and nxt == "/":
                block_depth -= 1
                index += 2
                if block_depth <= 0:
                    state = "normal"
                continue
            index += 1
            continue
        if state == "dollar":
            if sql_text.startswith(dollar_tag, index):
                index += len(dollar_tag)
                state = "normal"
                dollar_tag = None
            else:
                index += 1
            continue

        if char == "'":
            state = "single"
            index += 1
            continue
        if char == '"':
            state = "double"
            index += 1
            continue
        if char == "-" and nxt == "-":
            state = "line_comment"
            index += 2
            continue
        if char == "/" and nxt == "*":
            state = "block_comment"
            block_depth = 1
            index += 2
            continue
        if char == "$":
            match = _DOLLAR_QUOTE_RE.match(sql_text, index)
            if match:
                dollar_tag = match.group(0)
                state = "dollar"
                index += len(dollar_tag)
                continue
        if char == "(":
            depth += 1
            index += 1
            continue
        if char == ")":
            depth = max(depth - 1, 0)
            index += 1
            continue
        if char.isalpha() or char == "_":
            start = index
            index += 1
            while index < len(sql_text) and (sql_text[index].isalnum() or sql_text[index] in {"_", "$"}):
                index += 1
            tokens.append((sql_text[start:index].upper(), depth))
            continue
        index += 1

    return tokens


class QueryOneValidator(models.AbstractModel):
    _name = "queryone.validator"
    _description = "QueryOne Definition Validator"

    def _validate_definition(self, query):
        query.ensure_one()
        if query.execution_mode == "sql":
            return self._validate_sql(query)
        if query.execution_mode == "orm":
            return self._validate_orm(query)
        if query.execution_mode == "handler":
            return self._validate_handler(query)
        raise ValidationError(_("Unsupported QueryOne execution mode."))

    def _validate_sql(self, query):
        sql_text = (query.sql_text or "").strip()
        if not sql_text:
            raise ValidationError(_("SQL Statement is required for SQL execution mode."))

        statements = [statement for statement in _split_sql_statements(sql_text) if _sql_tokens(statement)]
        if len(statements) != 1:
            raise ValidationError(_("QueryOne accepts exactly one SQL statement per definition."))

        tokens = _sql_tokens(statements[0])
        words = [word for word, _depth in tokens]
        if not words:
            raise ValidationError(_("SQL statement could not be classified."))

        first = words[0]
        # Because QueryOne accepts exactly one statement, dangerous statement classes
        # are rejected by their leading keyword.  Do not reject a safe SELECT merely
        # because a column happens to be named ``set`` or ``security``.
        if first in _SQL_FORBIDDEN:
            raise ValidationError(
                _("SQL statement class '%s' is blocked by QueryOne.") % first
            )

        if first == "EXPLAIN":
            if any(word in {"INSERT", "UPDATE", "DELETE"} for word in words):
                raise ValidationError(_("EXPLAIN is allowed only for read-only SELECT statements."))
            classified = "select"
        elif first == "WITH":
            # V1 permits read-only CTEs only. Data-modifying CTEs are intentionally
            # blocked because classifying nested side effects safely requires a real AST.
            if any(word in {"INSERT", "UPDATE", "DELETE"} for word in words):
                raise ValidationError(_("Data-modifying CTEs are blocked in QueryOne v1."))
            top_level_dml = [word for word, depth in tokens if depth == 0 and word in _SQL_DML]
            classified = top_level_dml[0].lower() if top_level_dml else None
        else:
            classified = first.lower() if first in _SQL_DML else None

        if classified not in {"select", "insert", "update", "delete"}:
            raise ValidationError(_("Only SELECT, INSERT, UPDATE, and DELETE are supported in SQL mode."))

        if classified == "select":
            self._validate_read_only_select(tokens, words, first)

        if query.operation_type != classified:
            raise ValidationError(
                _("Operation Type is %(configured)s but the SQL is classified as %(actual)s.")
                % {"configured": query.operation_type.upper(), "actual": classified.upper()}
            )

        if classified in {"update", "delete"}:
            has_top_level_where = any(word == "WHERE" and depth == 0 for word, depth in tokens)
            if not has_top_level_where and not query.allow_full_table_write:
                raise ValidationError(
                    _(
                        "UPDATE/DELETE without a top-level WHERE is blocked. QueryOne Administrator "
                        "must explicitly allow a full-table write."
                    )
                )

        if _POSITIONAL_PLACEHOLDER_RE.search(sql_text):
            raise ValidationError(
                _("Saved SQL must use named placeholders such as %(company_id)s, not positional %s placeholders.")
            )
        placeholders = set(_NAMED_PLACEHOLDER_RE.findall(sql_text))
        parameters = set(query.parameter_ids.mapped("name"))
        missing = sorted(placeholders - parameters)
        unused = sorted(parameters - placeholders)
        if missing:
            raise ValidationError(_("SQL references undefined parameters: %s") % ", ".join(missing))
        if unused:
            raise ValidationError(_("Defined SQL parameters are not used by the statement: %s") % ", ".join(unused))

        risk = {
            "select": "low",
            "insert": "medium",
            "update": "high" if query.allow_full_table_write else "medium",
            "delete": "high",
        }[classified]
        return {
            "risk_level": risk,
            "classification": classified,
            "message": _("SQL definition is structurally valid and classified as %s.") % classified.upper(),
        }

    @staticmethod
    def _validate_read_only_select(tokens, words, first):
        """Reject known SELECT forms/functions that can mutate or lock state.

        This is deliberately conservative. QueryOne does not claim that a textual
        SQL scanner can prove PostgreSQL semantic purity; privileged authorship,
        approval and policy remain required even after this check.
        """
        token_set = set(words)
        dangerous = sorted(token_set.intersection(_SQL_SELECT_SIDE_EFFECT_TOKENS))
        if dangerous:
            raise ValidationError(
                _("SELECT contains a side-effect-capable PostgreSQL function/token blocked by QueryOne: %s")
                % ", ".join(dangerous)
            )

        # PostgreSQL SELECT INTO creates a table. It must never pass through the
        # read-only SELECT lane.
        if "INTO" in token_set:
            raise ValidationError(_("SELECT INTO is blocked because it creates database objects."))

        top_level = [word for word, depth in tokens if depth == 0]
        for index, word in enumerate(top_level):
            if word != "FOR":
                continue
            tail = top_level[index + 1 : index + 5]
            if "UPDATE" in tail or "SHARE" in tail:
                raise ValidationError(
                    _(
                        "SELECT FOR UPDATE/SHARE is blocked because the QueryOne SELECT lane must not "
                        "acquire business-row locks."
                    )
                )

        # EXPLAIN ANALYZE actually executes the statement. Plain EXPLAIN remains
        # useful for diagnostics without intentionally running the SELECT body.
        if first == "EXPLAIN" and "ANALYZE" in token_set:
            raise ValidationError(_("EXPLAIN ANALYZE is blocked in the read-only SELECT lane."))

    def _validate_orm(self, query):
        if not query.orm_model:
            raise ValidationError(_("Odoo Model is required for ORM execution mode."))
        if query.orm_model not in self.env:
            raise ValidationError(_("Odoo model '%s' is not installed in the current database.") % query.orm_model)

        model = self.env[query.orm_model]
        if getattr(model, "_transient", False):
            raise ValidationError(_("Transient models are not valid QueryOne business-data targets."))
        if not getattr(model, "_auto", True):
            raise ValidationError(_("ORM operations on _auto=False models are blocked by QueryOne."))

        blocked = self.env["queryone.policy.service"]._blocked_orm_models()
        if query.orm_model in blocked and not query.allow_sensitive_model:
            raise ValidationError(
                _("Model '%s' is classified as security-sensitive and is blocked by default.") % query.orm_model
            )

        values = self._load_json(query.orm_values_json or "{}", "ORM Values JSON")
        domain = self._load_json(query.domain_json or "[]", "ORM Domain JSON")
        if not isinstance(values, dict):
            raise ValidationError(_("ORM Values JSON must be a JSON object."))
        if not isinstance(domain, list):
            raise ValidationError(_("ORM Domain JSON must be a JSON list."))

        self._validate_orm_value_fields(model, values)

        if query.operation_type == "create":
            if not values:
                raise ValidationError(_("ORM Create requires at least one field value."))
        elif query.operation_type in {"write", "unlink"}:
            if not domain and not query.allow_full_table_write:
                raise ValidationError(_("ORM Write/Delete requires a non-empty domain."))
            if query.operation_type == "write" and not values:
                raise ValidationError(_("ORM Write requires at least one field value."))
        else:
            raise ValidationError(_("Unsupported ORM operation."))

        self._validate_template_parameters(values, query)
        self._validate_template_parameters(domain, query)

        risk = {
            "create": "medium",
            "write": "high" if query.allow_full_table_write else "medium",
            "unlink": "high",
        }[query.operation_type]
        return {
            "risk_level": risk,
            "classification": query.operation_type,
            "message": _("ORM definition is structurally valid for model %s.") % query.orm_model,
        }

    @staticmethod
    def _validate_orm_value_fields(model, values):
        """Keep generic ORM mode deliberately simple and provenance-transparent.

        x2many command payloads can create/update additional business records whose
        lifecycle is not represented by the generic QueryOne provenance item. Such
        application workflows belong in a registered bridge handler.
        """
        automatic = {"id", "create_uid", "create_date", "write_uid", "write_date", "__last_update"}
        for field_name in values:
            field = model._fields.get(field_name)
            if not field:
                raise ValidationError(
                    _("Field '%(field)s' does not exist on model '%(model)s'.")
                    % {"field": field_name, "model": model._name}
                )
            if field_name in automatic:
                raise ValidationError(
                    _("Automatic field '%s' cannot be assigned by generic QueryOne ORM mode.")
                    % field_name
                )
            if field.type in {"one2many", "many2many"}:
                raise ValidationError(
                    _(
                        "Generic QueryOne ORM mode does not accept x2many field '%s'. Use a registered "
                        "bridge handler so all business side effects and provenance remain explicit."
                    )
                    % field_name
                )

    def _validate_handler(self, query):
        if query.operation_type != "handler":
            raise ValidationError(_("Registered Handler mode requires the Handler operation type."))
        if not query.handler_code:
            raise ValidationError(_("Handler Code is required."))
        handler = self.env["queryone.handler.registry"]._get_handler(query.handler_code)
        if not handler:
            raise ValidationError(
                _("Handler '%s' is not registered by installed QueryOne bridge code.") % query.handler_code
            )
        risk = handler.get("risk_level", "high")
        if risk not in {"low", "medium", "high"}:
            raise ValidationError(_("Registered handler returned an invalid risk classification."))
        return {
            "risk_level": risk,
            "classification": "handler",
            "message": _("Registered handler '%s' is available.") % query.handler_code,
        }

    @staticmethod
    def _load_json(raw_value, label):
        try:
            return json.loads(raw_value or "null")
        except (TypeError, ValueError) as exc:
            raise ValidationError(_("%s contains invalid JSON: %s") % (label, exc)) from exc

    def _validate_template_parameters(self, value, query):
        defined = set(query.parameter_ids.mapped("name"))
        referenced = set()

        def visit(node):
            if isinstance(node, dict):
                if set(node) == {"$param"}:
                    referenced.add(str(node["$param"]))
                    return
                for child in node.values():
                    visit(child)
            elif isinstance(node, list):
                for child in node:
                    visit(child)

        visit(value)
        missing = sorted(referenced - defined)
        if missing:
            raise ValidationError(_("ORM template references undefined parameters: %s") % ", ".join(missing))
