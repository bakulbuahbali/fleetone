"""Small, testable reminder policies. No eval, SQL text, or business mutations."""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
import hashlib
import json
import math
import operator
import pytz


@dataclass(frozen=True)
class Decision:
    level: int = 0
    cycle: str = ""
    due: object = None
    summary: str = ""


def fingerprint(values):
    return hashlib.sha256(
        json.dumps(values, default=str, sort_keys=True).encode()
    ).hexdigest()[:32]


def utc_datetime(value, timezone="Asia/Makassar"):
    if not value:
        return None
    if isinstance(value, str):
        value = (
            datetime.fromisoformat(value)
            if len(value) > 10
            else date.fromisoformat(value)
        )
    if isinstance(value, datetime):
        return (
            value.astimezone(pytz.UTC).replace(tzinfo=None) if value.tzinfo else value
        )
    local = pytz.timezone(timezone).localize(datetime.combine(value, time(8, 0)))
    return local.astimezone(pytz.UTC).replace(tzinfo=None)


def date_decision(value, now, lead_days, soon_days, timezone, cycle=None):
    date_only = (isinstance(value, date) and not isinstance(value, datetime)) or (
        isinstance(value, str) and len(value) == 10
    )
    due = utc_datetime(value, timezone)
    if not due or now < due - timedelta(days=lead_days):
        return Decision()
    remaining = (due - now).total_seconds() / 86400
    if date_only:
        zone = pytz.timezone(timezone)
        current_day = pytz.UTC.localize(now).astimezone(zone).date()
        due_day = pytz.UTC.localize(due).astimezone(zone).date()
        days = (due_day - current_day).days
        level = (
            4 if days < 0 else 3 if days == 0 else 2 if remaining <= soon_days else 1
        )
    else:
        level = (
            4
            if remaining < 0
            else 3 if remaining == 0 else 2 if remaining <= soon_days else 1
        )
    return Decision(
        level,
        fingerprint(cycle if cycle is not None else [due]),
        due,
        "Due %s; sisa %.2f hari." % (due.isoformat(), remaining),
    )


def stale_decision(value, now, hours, timezone, cycle=None):
    anchor = utc_datetime(value, timezone)
    if not anchor:
        return Decision()
    due = anchor + timedelta(hours=hours)
    if now < due:
        return Decision()
    return Decision(
        3 if now == due else 4,
        fingerprint(cycle if cycle is not None else [anchor]),
        due,
        "Melewati SLA %.2f jam; acuan %s." % (hours, anchor.isoformat()),
    )


def field_value(record, path):
    value = record
    for part in path.split("."):
        if not value:
            return False
        value = value[part] if hasattr(value, "_fields") else getattr(value, part)
    return value


def predicate(record, node, settings):
    if node is None:
        return True
    if "all" in node:
        return all(predicate(record, n, settings) for n in node["all"])
    if "any" in node:
        return any(predicate(record, n, settings) for n in node["any"])
    left = field_value(record, node["field"])
    right = node.get("value")
    if isinstance(right, dict):
        right = (
            field_value(record, right["field"])
            if "field" in right
            else settings[right["parameter"]]
        )
    op = node["op"]
    if op == "truth":
        return bool(left) == bool(right)
    if op == "in":
        return left in right
    if op == "not in":
        return left not in right
    operations = {
        "=": operator.eq,
        "!=": operator.ne,
        ">": operator.gt,
        ">=": operator.ge,
        "<": operator.lt,
        "<=": operator.le,
    }
    if op not in operations:
        raise ValueError("Unsupported policy operator: " + op)
    if isinstance(left, float) and not math.isfinite(left):
        raise ValueError("Non-finite source measurement")
    return operations[op](left, right)


def expression_paths(node):
    if not node:
        return []
    if "all" in node or "any" in node:
        return [
            p for n in node.get("all", node.get("any", [])) for p in expression_paths(n)
        ]
    result = [node["field"]]
    if isinstance(node.get("value"), dict) and "field" in node["value"]:
        result.append(node["value"]["field"])
    return result
