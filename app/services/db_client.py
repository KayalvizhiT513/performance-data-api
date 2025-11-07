from app.config import get_supabase

supabase = get_supabase()

# =========================
# 1. Fetch all portfolios (optionally filtered)
# =========================
def get_portfolios(portfolio_id: int = None, status: str = None):
    query = supabase.table("portfolios").select("*")
    if portfolio_id:
        query = query.eq("id", portfolio_id)
    if status:
        query = query.eq("status", status)
    return query.execute().data


# =========================
# 2. Fetch all benchmarks (optionally filtered)
# =========================
def get_benchmarks(benchmark_id: int = None):
    query = supabase.table("benchmarks").select("*")
    if benchmark_id:
        query = query.eq("id", benchmark_id)
    return query.execute().data


# =========================
# 3. Fetch benchmark returns (optionally by benchmark and date range)
# =========================
def get_benchmark_returns(benchmark_id: int = None, start_date=None, end_date=None):
    query = supabase.table("benchmark_returns").select("*")
    if benchmark_id:
        query = query.eq("benchmark_id", benchmark_id)
    if start_date:
        query = query.gte("month_start_date", start_date)
    if end_date:
        query = query.lte("month_end_date", end_date)
    return query.execute().data


# =========================
# 4. Fetch portfolio returns (optionally by portfolio, date range, or benchmark)
# =========================
def get_portfolio_returns(portfolio_id: int = None, benchmark_id: int = None, start_date=None, end_date=None):
    query = supabase.table("portfolio_returns").select("*")
    if portfolio_id:
        query = query.eq("portfolio_id", portfolio_id)
    if benchmark_id:
        query = query.eq("benchmark_id", benchmark_id)
    if start_date:
        query = query.gte("month_start_date", start_date)
    if end_date:
        query = query.lte("month_end_date", end_date)
    return query.execute().data


# =========================
# 5. Fetch a portfolio along with its primary benchmark details
# (Join portfolios and benchmarks)
# =========================
def get_portfolio_with_benchmark(portfolio_id: int):
    # Get portfolio
    portfolio = supabase.table("portfolios").select("*").eq("id", portfolio_id).execute().data
    if not portfolio:
        return None

    # Get primary benchmark for that portfolio
    benchmark_id = portfolio[0]["primary_benchmark_id"]
    benchmark = supabase.table("benchmarks").select("*").eq("id", benchmark_id).execute().data

    # Combine both datasets
    result = {
        "portfolio": portfolio[0],
        "benchmark": benchmark[0] if benchmark else None
    }
    return result

