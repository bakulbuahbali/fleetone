from datetime import date, datetime
from decimal import Decimal

from odoo import fields, models


class QueryOneResultSerializer(models.AbstractModel):
    """Convert database/ORM values to bounded JSON-safe audit previews."""

    _name = "queryone.result.serializer"
    _description = "QueryOne Result Serializer"

    def _serialize_rows(self, rows):
        return [[self._serialize_value(value) for value in row] for row in rows]

    def _serialize_value(self, value):
        if value is None or isinstance(value, (str, int, float, bool)):
            return value
        if isinstance(value, Decimal):
            return str(value)
        if isinstance(value, datetime):
            return fields.Datetime.to_string(value)
        if isinstance(value, date):
            return fields.Date.to_string(value)
        if isinstance(value, bytes):
            return f"<binary:{len(value)} bytes>"
        if isinstance(value, (list, tuple)):
            return [self._serialize_value(item) for item in value]
        if isinstance(value, dict):
            return {str(key): self._serialize_value(item) for key, item in value.items()}
        return str(value)
