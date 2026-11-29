from urllib.parse import quote

from mcp.server.fastmcp import Context, FastMCP

from app.models.apis import ApiDefinitionInput, ApiMethod
from app.services.apis import _serialize_api, call_api_endpoint


def register_api_tools(mcp: FastMCP) -> None:
    @mcp.tool()
    def list_apis(
        ctx: Context,
        document_id: str,
        page: int = 1,
        limit: int = 10,
        q: str | None = None,
        method: ApiMethod | None = None,
    ) -> str:
        """List APIs in a document; OWNER and MEMBER roles are allowed."""
        query: dict[str, str | int] = {"page": page, "limit": limit}
        if q is not None:
            query["q"] = q
        if method is not None:
            query["method"] = method

        return call_api_endpoint(
            ctx,
            "GET",
            f"/mcp/apis/{quote(document_id, safe='')}",
            query=query,
        )

    @mcp.tool()
    def get_api(ctx: Context, document_id: str, api_id: str) -> str:
        """Get API details; caller must be an OWNER or MEMBER of its document."""
        return call_api_endpoint(
            ctx,
            "GET",
            f"/mcp/apis/{quote(document_id, safe='')}/{quote(api_id, safe='')}",
        )

    @mcp.tool()
    def search_apis(ctx: Context, q: str | None = None) -> str:
        """Search APIs across documents the caller has joined."""
        query = {"q": q} if q is not None else None
        return call_api_endpoint(ctx, "GET", "/mcp/apis/search", query=query)

    @mcp.tool()
    def create_api(
        ctx: Context,
        document_id: str,
        api: ApiDefinitionInput,
    ) -> str:
        """Create an API; OWNER and MEMBER roles are allowed and plan limits apply."""
        return call_api_endpoint(
            ctx,
            "POST",
            f"/mcp/apis/{quote(document_id, safe='')}",
            payload=_serialize_api(api),
        )

    @mcp.tool()
    def create_multiple_apis(
        ctx: Context,
        document_id: str,
        apis: list[ApiDefinitionInput],
    ) -> str:
        """Create multiple APIs; OWNER and MEMBER roles are allowed and plan limits apply."""
        return call_api_endpoint(
            ctx,
            "POST",
            f"/mcp/apis/{quote(document_id, safe='')}/multiple",
            payload=[_serialize_api(api) for api in apis],
        )

    @mcp.tool()
    def duplicate_api(ctx: Context, document_id: str, api_id: str) -> str:
        """Duplicate an API; OWNER and MEMBER roles are allowed and plan limits apply."""
        return call_api_endpoint(
            ctx,
            "POST",
            f"/mcp/apis/{quote(document_id, safe='')}/{quote(api_id, safe='')}/duplicate",
        )

    @mcp.tool()
    def update_api(
        ctx: Context,
        document_id: str,
        api_id: str,
        api: ApiDefinitionInput,
    ) -> str:
        """Update an API; OWNER and MEMBER roles are allowed."""
        return call_api_endpoint(
            ctx,
            "PATCH",
            f"/mcp/apis/{quote(document_id, safe='')}/{quote(api_id, safe='')}",
            payload=_serialize_api(api),
        )

    @mcp.tool()
    def delete_api(ctx: Context, document_id: str, api_id: str) -> str:
        """Delete an API; only its OWNER or creator who remains joined can do this."""
        return call_api_endpoint(
            ctx,
            "DELETE",
            f"/mcp/apis/{quote(document_id, safe='')}/{quote(api_id, safe='')}",
        )
