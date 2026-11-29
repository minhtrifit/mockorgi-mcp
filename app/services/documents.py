import json

from mcp.server.fastmcp import Context

from app.services.main import _get_user_safe_key, request_server_api


def call_document_api(
    ctx: Context,
    method: str,
    path: str,
    query: dict[str, str | int] | None = None,
    payload: dict[str, object] | None = None,
) -> str:
    result = request_server_api(
        _get_user_safe_key(ctx),
        path,
        method=method,
        query=query,
        payload=payload,
    )
    return json.dumps(result, ensure_ascii=False, indent=2)
