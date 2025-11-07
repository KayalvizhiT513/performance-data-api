import json
import os
import sys
import types
from pathlib import Path
from typing import Any, Dict, List
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

os.environ.setdefault("SUPABASE_URL", "https://example.local")
os.environ.setdefault("SUPABASE_KEY", "test-key")
os.environ.setdefault("SUPABASE_DB_URL", "postgresql://user:pass@localhost:5432/db")

if "supabase" not in sys.modules:
    fake_module = types.ModuleType("supabase")

    class _FakeSupabaseClient:
        def table(self, *_args: Any, **_kwargs: Any) -> "_FakeSupabaseClient":
            return self

        def select(self, *_args: Any, **_kwargs: Any) -> "_FakeSupabaseClient":
            return self

        def execute(self) -> Any:
            raise RuntimeError("Supabase client should not be used in this test")

        def eq(self, *_args: Any, **_kwargs: Any) -> "_FakeSupabaseClient":
            return self

        def gte(self, *_args: Any, **_kwargs: Any) -> "_FakeSupabaseClient":
            return self

        def lte(self, *_args: Any, **_kwargs: Any) -> "_FakeSupabaseClient":
            return self

    def _create_client(_url: str, _key: str) -> _FakeSupabaseClient:
        return _FakeSupabaseClient()

    fake_module.Client = _FakeSupabaseClient
    fake_module.create_client = _create_client
    sys.modules["supabase"] = fake_module

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app  # noqa: E402
from app.services import schema_metadata  # noqa: E402
from app.services.nl_query_executor import NLQueryExecutor  # noqa: E402


class FakeLLM:
    def __init__(self, sql_to_return: str) -> None:
        self.sql_to_return = sql_to_return
        self.prompts: List[str] = []

    def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        assert "portfolios" in prompt
        return json.dumps({"sql": self.sql_to_return, "params": {}})


class NLQueryExecutorIntegrationTest(unittest.TestCase):
    def setUp(self) -> None:
        schema_metadata._schema_cache = None  # type: ignore[attr-defined]
        schema_metadata._cache_expires_at = 0.0  # type: ignore[attr-defined]

    def test_natural_language_pipeline_generates_and_executes_sql(self) -> None:
        client = TestClient(app)
        user_question = "Show me the first 5 portfolio titles."
        expected_sql = "SELECT id, title FROM portfolios ORDER BY id LIMIT 5;"
        fake_rows: List[Dict[str, Any]] = [
            {"id": 1, "title": "Alpha"},
            {"id": 2, "title": "Beta"},
        ]

        def fake_execute_sql(query: str, params: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
            if "information_schema.columns" in query:
                return [
                    {"table_name": "portfolios", "column_name": "id", "data_type": "integer"},
                    {"table_name": "portfolios", "column_name": "title", "data_type": "text"},
                ]
            self.assertEqual(expected_sql, query)
            self.assertIsNone(params)
            return fake_rows

        llm = FakeLLM(expected_sql)

        with patch("app.routes.execute_sql", side_effect=fake_execute_sql), \
             patch("app.services.schema_metadata.execute_sql", side_effect=fake_execute_sql):
            executor = NLQueryExecutor(client, llm)
            result = executor.run(user_question)

        self.assertEqual(result["sql"], expected_sql)
        self.assertIsNone(result["params"])
        self.assertEqual(result["rows"], fake_rows)
        self.assertEqual(len(llm.prompts), 1)
        self.assertIn(user_question, llm.prompts[0])

    def test_post_processing_replaces_portfolio_name_column(self) -> None:
        client = TestClient(app)
        user_question = "Portfolio returns between two dates"
        llm_sql = (
            "SELECT portfolios.id, portfolios.portfolio_name, returns.return_value "
            "FROM portfolios JOIN returns ON portfolios.id = returns.portfolio_id"
        )
        expected_sql = (
            "SELECT portfolios.id, portfolios.title, returns.return_value "
            "FROM portfolios JOIN returns ON portfolios.id = returns.portfolio_id"
        )
        fake_rows: List[Dict[str, Any]] = [{"id": 1, "title": "Fund", "return_value": 0.01}]

        def fake_execute_sql(query: str, params: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
            if "information_schema.columns" in query:
                return [
                    {"table_name": "portfolios", "column_name": "id", "data_type": "integer"},
                    {"table_name": "portfolios", "column_name": "title", "data_type": "text"},
                    {"table_name": "returns", "column_name": "return_value", "data_type": "numeric"},
                    {"table_name": "returns", "column_name": "portfolio_id", "data_type": "integer"},
                ]
            self.assertEqual(expected_sql, query)
            return fake_rows

        llm = FakeLLM(llm_sql)

        with patch("app.routes.execute_sql", side_effect=fake_execute_sql), \
             patch("app.services.schema_metadata.execute_sql", side_effect=fake_execute_sql):
            executor = NLQueryExecutor(client, llm)
            result = executor.run(user_question)

        self.assertEqual(result["sql"], expected_sql)
        self.assertEqual(result["rows"], fake_rows)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
