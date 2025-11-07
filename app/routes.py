from typing import Any, Dict, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.services import db_client
from app.services.sql_executor import execute_sql

router = APIRouter()

# =========================
# Database Routes (new)
# =========================

@router.get("/portfolios")
def list_portfolios(portfolio_id: Optional[int] = Query(None), status: Optional[str] = Query(None)):
    """
    Fetch all portfolios or a specific portfolio by ID or status.
    """
    try:
        return db_client.get_portfolios(portfolio_id=portfolio_id, status=status)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/benchmarks")
def list_benchmarks(benchmark_id: Optional[int] = Query(None)):
    """
    Fetch all benchmarks or a specific benchmark by ID.
    """
    try:
        return db_client.get_benchmarks(benchmark_id=benchmark_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/benchmark-returns")
def list_benchmark_returns(
    benchmark_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    """
    Fetch monthly benchmark returns, optionally filtered by benchmark and date range.
    """
    try:
        return db_client.get_benchmark_returns(benchmark_id=benchmark_id, start_date=start_date, end_date=end_date)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/portfolio-returns")
def list_portfolio_returns(
    portfolio_id: Optional[int] = Query(None),
    benchmark_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    """
    Fetch monthly portfolio returns, optionally filtered by portfolio, benchmark, and date range.
    """
    try:
        return db_client.get_portfolio_returns(
            portfolio_id=portfolio_id,
            benchmark_id=benchmark_id,
            start_date=start_date,
            end_date=end_date
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/portfolio/{portfolio_id}/benchmark")
def get_portfolio_with_primary_benchmark(portfolio_id: int):
    """
    Fetch a portfolio along with its primary benchmark details.
    """
    try:
        data = db_client.get_portfolio_with_benchmark(portfolio_id)
        if not data:
            raise HTTPException(status_code=404, detail="Portfolio not found")
        return data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

