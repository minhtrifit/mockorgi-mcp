import json

from mcp.server.fastmcp import Context

from app.models.apis import ApiDefinitionInput
from app.services.main import _get_user_safe_key, request_server_api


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
