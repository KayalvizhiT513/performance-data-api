from app.config import get_supabase

supabase = get_supabase()

def fetch_portfolios():
    data = supabase.table("portfolios").select("*").execute()
    return data.data

def fetch_benchmarks():
    data = supabase.table("benchmarks").select("*").execute()
    return data.data

def fetch_returns(portfolio_id: int, start_date=None, end_date=None):
    query = supabase.table("portfolio_returns").select("*").eq("portfolio_id", portfolio_id)
    if start_date:
        query = query.gte("date", start_date)
    if end_date:
        query = query.lte("date", end_date)
    return query.execute().data
