from __future__ import annotations

from time import monotonic
from typing import Any, Dict

from app.services.sql_executor import execute_sql

_CACHE_TTL_SECONDS = 300
_schema_cache: Dict[str, Any] | None = None
_cache_expires_at: float = 0.0


def _build_schema(rows: list[Dict[str, Any]]) -> Dict[str, Any]:
    schema: Dict[str, Dict[str, Dict[str, str]]] = {}
    for row in rows:
        table = row["table_name"]
        column = row["column_name"]
        data_type = row["data_type"]

        table_entry = schema.setdefault(table, {"columns": {}})
        table_entry["columns"][column] = data_type

    return schema


def get_schema_metadata(force_refresh: bool = False) -> Dict[str, Any]:
    global _schema_cache, _cache_expires_at

    now = monotonic()
    if not force_refresh and _schema_cache is not None and now < _cache_expires_at:
        return _schema_cache

    query = (
        "SELECT table_name, column_name, data_type "
        "FROM information_schema.columns "
        "WHERE table_schema = 'public' "
        "ORDER BY table_name, ordinal_position"
    )

    rows = execute_sql(query)
    schema = _build_schema(rows)

    _schema_cache = schema
    _cache_expires_at = now + _CACHE_TTL_SECONDS

    return schema
