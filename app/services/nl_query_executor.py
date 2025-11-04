from __future__ import annotations

import json
from typing import Any, Dict, Optional, Protocol


class LLMClient(Protocol):
    def complete(self, prompt: str) -> str:  # pragma: no cover - protocol definition
        ...


class APIClient(Protocol):
    def get(self, url: str) -> Any:  # pragma: no cover - protocol definition
        ...

    def post(self, url: str, json: Dict[str, Any]) -> Any:  # pragma: no cover - protocol definition
        ...


PROMPT_TEMPLATE = (
    "You are an assistant that writes PostgreSQL queries. Given the database schema below, "
    "answer the user's question with a single SQL query. Return a JSON object with keys 'sql' "
    "and optional 'params'.\n\nSchema:\n{schema}\n\nQuestion: {question}\n\nRespond with JSON."
)


class NLQueryExecutor:
    def __init__(self, api_client: APIClient, llm_client: LLMClient) -> None:
        self._api_client = api_client
        self._llm_client = llm_client

    def run(self, user_input: str) -> Dict[str, Any]:
        schema = self._fetch_schema()
        prompt = self._build_prompt(user_input, schema)
        sql, params = self._generate_sql(prompt)
        rows = self._execute_query(sql, params)
        return {"sql": sql, "params": params, "rows": rows}

    def _fetch_schema(self) -> Dict[str, Any]:
        response = self._api_client.get("/schema")
        if response.status_code != 200:
            raise RuntimeError(f"Failed to fetch schema: {response.status_code}")
        return response.json()

    def _build_prompt(self, user_input: str, schema: Dict[str, Any]) -> str:
        schema_str = json.dumps(schema, indent=2, sort_keys=True)
        return PROMPT_TEMPLATE.format(schema=schema_str, question=user_input)

    def _generate_sql(self, prompt: str) -> tuple[str, Optional[Dict[str, Any]]]:
        raw_response = self._llm_client.complete(prompt)
        try:
            parsed = json.loads(raw_response)
        except json.JSONDecodeError as exc:
            raise RuntimeError("LLM response is not valid JSON") from exc

        if "sql" not in parsed or not isinstance(parsed["sql"], str):
            raise RuntimeError("LLM response missing 'sql' field")

        params = parsed.get("params")
        if params is not None and not isinstance(params, dict):
            raise RuntimeError("LLM 'params' field must be an object when provided")

        return parsed["sql"].strip(), params

    def _execute_query(self, sql: str, params: Optional[Dict[str, Any]]) -> Any:
        payload: Dict[str, Any] = {"sql": sql}
        if params:
            payload["params"] = params

        response = self._api_client.post("/query", json=payload)
        if response.status_code != 200:
            detail = response.json().get("detail") if response.headers.get("content-type", "").startswith("application/json") else response.text
            raise RuntimeError(f"Query execution failed ({response.status_code}): {detail}")

        data = response.json()
        return data.get("rows", [])
