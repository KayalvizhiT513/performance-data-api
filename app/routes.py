from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services import db_client, schema_metadata
from app.services.sql_executor import execute_sql

router = APIRouter()

@router.get("/schema")
def get_schema(refresh: bool = False):
    try:
        return schema_metadata.get_schema_metadata(force_refresh=refresh)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


class SQLQueryPayload(BaseModel):
    sql: str = Field(..., description="Parameterized SQL statement to execute")
    params: Optional[Dict[str, Any]] = Field(default=None, description="Named parameters for the SQL query")


@router.post("/query")
def run_sql_query(payload: SQLQueryPayload):
    try:
        rows = execute_sql(payload.sql, payload.params)
        return {"rows": rows}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

@router.get("/portfolios")
def list_portfolios():
    return db_client.fetch_portfolios()

@router.get("/benchmarks")
def list_benchmarks():
    return db_client.fetch_benchmarks()

@router.get("/returns/{portfolio_id}")
def get_portfolio_returns(portfolio_id: int, start_date: str = None, end_date: str = None):
    try:
        return db_client.fetch_returns(portfolio_id, start_date, end_date)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
