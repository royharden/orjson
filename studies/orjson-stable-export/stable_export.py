"""Bounded, in-memory synthetic manifest export; no parsing or I/O."""

import re

import orjson

INVALID_INPUT = b'{"error":"INVALID_INPUT"}'
_ID = re.compile(r"[A-Za-z0-9_-]{1,20}")


def export_manifest(value: object) -> bytes:
    """Return sorted JSON bytes or one fixed redacted error byte string.

    Only an exact dict with exact string keys/id and an exact integer count
    is accepted. No coercion, subclasses, floats, nested values, or bools.
    """
    if type(value) is not dict:
        return INVALID_INPUT
    if any(type(key) is not str for key in value):
        return INVALID_INPUT
    if value.keys() != {"id", "count"}:
        return INVALID_INPUT
    identifier, count = value["id"], value["count"]
    if type(identifier) is not str or _ID.fullmatch(identifier) is None:
        return INVALID_INPUT
    if type(count) is not int or not 0 <= count <= 1000:
        return INVALID_INPUT
    try:
        return orjson.dumps(value, option=orjson.OPT_SORT_KEYS)
    except Exception:
        # Do not expose serializer diagnostics, input, or exception chains.
        return INVALID_INPUT
