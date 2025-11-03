from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Dict, Iterable, Optional

try:
    import psycopg
    from psycopg.rows import dict_row
except ImportError as exc:  # pragma: no cover - handled at runtime
    psycopg = None  # type: ignore
    dict_row = None  # type: ignore
    _IMPORT_ERROR = exc
else:
    _IMPORT_ERROR = None

from app.config import get_database_dsn


@contextmanager
def _cursor() -> Iterable["psycopg.Cursor[Dict[str, Any]]"]:
    if psycopg is None or dict_row is None:
        raise RuntimeError(
            "psycopg is required to execute SQL queries. Install the 'psycopg[binary]' extra and ensure it is available."
        ) from _IMPORT_ERROR

    dsn = get_database_dsn()
    with psycopg.connect(dsn, autocommit=True) as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            yield cursor


def execute_sql(query: str, params: Optional[Dict[str, Any]] = None) -> list[Dict[str, Any]]:
    """Execute a SQL statement and return rows as dictionaries."""

    if not query or not query.strip():
        raise ValueError("SQL query must be a non-empty string.")

    params = params or {}

    try:
        with _cursor() as cursor:
            cursor.execute(query, params)
            if cursor.description:
                return list(cursor.fetchall())
            return []
    except Exception as exc:
        raise RuntimeError(f"Failed to execute SQL query: {exc}") from exc
