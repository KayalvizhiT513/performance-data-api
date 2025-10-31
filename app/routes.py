from fastapi import APIRouter, HTTPException
from app.services import db_client, schema_metadata

router = APIRouter()

@router.get("/schema")
def get_schema():
    return schema_metadata.SCHEMA_METADATA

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
