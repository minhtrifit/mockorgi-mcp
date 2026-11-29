import json
from urllib.parse import urlencode

from mcp.server.fastmcp import Context

from app.config import settings
from app.models.apis import ApiDefinitionInput
from app.services.main import _get_user_safe_key, request_server_api


def _generate_api_curl(
    api: dict[str, object],
    document_key: str,
    response: dict[str, object],
) -> str:
    api_name = api.get("name")
    method = api.get("method")
    queries = response.get("queries")
    headers = response.get("headers")
    body = response.get("body")

    if not isinstance(api_name, str) or not isinstance(method, str):
        raise RuntimeError("Mockorgi server returned invalid API details.")
    if not isinstance(queries, list) or not isinstance(headers, list):
        raise RuntimeError("Mockorgi server returned invalid API response details.")
    if body is not None and not isinstance(body, str):
        raise RuntimeError("Mockorgi server returned an invalid API response body.")

    query_params: list[tuple[str, str]] = []
    for query in queries:
        if not isinstance(query, dict):
            raise RuntimeError("Mockorgi server returned invalid API query details.")
        name = query.get("name")
        value = query.get("value")
        if not isinstance(name, str) or not isinstance(value, str):
            raise RuntimeError("Mockorgi server returned invalid API query details.")
        query_params.append((name, value))

    query_string = urlencode(query_params, safe="*-._~").replace("~", "%7E")
    url = f"{settings.API_BASE_URL.rstrip('/')}/mock/{document_key}{api_name}"
    if query_string:
        url += f"?{query_string}"

    parts = [f"curl '{url}'"]
    if method != "GET":
        parts.append(f"-X {method}")

    has_content_type = False
    for header in headers:
        if not isinstance(header, dict):
            raise RuntimeError("Mockorgi server returned invalid API header details.")
        name = header.get("name")
        value = header.get("value")
        if not isinstance(name, str) or not isinstance(value, str):
            raise RuntimeError("Mockorgi server returned invalid API header details.")
        has_content_type = has_content_type or name.lower() == "content-type"
        parts.append(f"-H '{name}: {value}'")

    if body:
        if not has_content_type:
            parts.append("-H 'Content-Type: application/json'")
        try:
            formatted_body = json.dumps(
                json.loads(body), ensure_ascii=False, separators=(",", ":")
            )
        except json.JSONDecodeError:
            formatted_body = body
        shell_body = formatted_body.replace("'", "\\'")
        parts.append(f"--data-raw '{shell_body}'")

    return " \\\n  ".join(parts)


def _serialize_api(api: ApiDefinitionInput) -> dict[str, object]:
    return api.model_dump(exclude_none=True)


def call_api_endpoint(
    ctx: Context,
    method: str,
    path: str,
    query: dict[str, str | int] | None = None,
    payload: dict[str, object] | list[dict[str, object]] | None = None,
) -> str:
    result = request_server_api(
        _get_user_safe_key(ctx),
        path,
        method=method,
        query=query,
        payload=payload,
    )
    return json.dumps(result, ensure_ascii=False, indent=2)
