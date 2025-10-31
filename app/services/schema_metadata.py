SCHEMA_METADATA = {
    "benchmarks": {
        "columns": {
            "id": "bigint",
            "benchmark_name": "text",
            "provider": "text",
            "base_currency": "text",
            "benchmark_type": "text",
            "composition": "text"
        }
    },
    "portfolios": {
        "columns": {
            "id": "bigint",
            "portfolio_name": "text",
            "strategy_type": "text",
            "base_currency": "text",
            "inception_date": "date",
            "primary_benchmark_id": "bigint",
            "status": "text"
        }
    },
    "portfolio_returns": {
        "columns": {
            "id": "bigint",
            "date": "date",
            "portfolio_id": "bigint",
            "portfolio_value": "numeric",
            "portfolio_return": "numeric",
            "benchmark_id": "bigint",
            "benchmark_return": "numeric",
            "risk_free_rate": "numeric"
        }
    },
    "benchmark_returns": {
        "columns": {
            "id": "bigint",
            "date": "date",
            "benchmark_id": "bigint",
            "benchmark_value": "numeric",
            "benchmark_return": "numeric"
        }
    }
}
