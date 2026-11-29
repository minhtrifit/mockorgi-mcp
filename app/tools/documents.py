from urllib.parse import quote

from mcp.server.fastmcp import Context, FastMCP

from app.services.documents import call_document_api


def register_document_tools(mcp: FastMCP) -> None:
    @mcp.tool()
    def list_documents(
        ctx: Context,
        page: int = 1,
        limit: int = 10,
        q: str | None = None,
        is_public: bool | None = None,
    ) -> str:
        """List documents the authenticated user owns or has joined."""
        query: dict[str, str | int] = {"page": page, "limit": limit}
        if q is not None:
            query["q"] = q
        if is_public is not None:
            query["isPublic"] = str(is_public).lower()

        return call_document_api(ctx, "GET", "/mcp/documents", query=query)

    @mcp.tool()
    def get_document(ctx: Context, document_id: str) -> str:
        """Get a document's details; caller must be its owner or a member."""
        return call_document_api(
            ctx, "GET", f"/mcp/documents/{quote(document_id, safe='')}"
        )

    @mcp.tool()
    def get_document_join(ctx: Context, document_id: str) -> str:
        """Get the caller's membership and usage for a joined document."""
        return call_document_api(
            ctx,
            "GET",
            f"/mcp/documents/{quote(document_id, safe='')}/join",
        )

    @mcp.tool()
    def list_document_members(
        ctx: Context, document_id: str, q: str | None = None
    ) -> str:
        """List members of a document; caller must be its owner or a member."""
        query = {"q": q} if q is not None else None
        return call_document_api(
            ctx,
            "GET",
            f"/mcp/documents/{quote(document_id, safe='')}/members",
            query=query,
        )

    @mcp.tool()
    def create_document(
        ctx: Context,
        name: str,
        banner: str | None = None,
        is_public: bool = False,
    ) -> str:
        """Create a document; the caller becomes its owner and plan limits apply."""
        payload: dict[str, object] = {"name": name, "isPublic": is_public}
        if banner is not None:
            payload["banner"] = banner

        return call_document_api(ctx, "POST", "/mcp/documents", payload=payload)

    @mcp.tool()
    def update_document(
        ctx: Context,
        document_id: str,
        name: str | None = None,
        banner: str | None = None,
        is_public: bool | None = None,
    ) -> str:
        """Update a document; only its owner can do this."""
        payload: dict[str, object] = {}
        if name is not None:
            payload["name"] = name
        if banner is not None:
            payload["banner"] = banner
        if is_public is not None:
            payload["isPublic"] = is_public
        if not payload:
            raise ValueError("Provide at least one document field to update.")

        return call_document_api(
            ctx,
            "PATCH",
            f"/mcp/documents/{quote(document_id, safe='')}",
            payload=payload,
        )

    @mcp.tool()
    def delete_document(ctx: Context, document_id: str) -> str:
        """Delete a document; only its owner can do this."""
        return call_document_api(
            ctx, "DELETE", f"/mcp/documents/{quote(document_id, safe='')}"
        )

    @mcp.tool()
    def add_document_member(ctx: Context, document_id: str, email: str) -> str:
        """Add a member to a document; only its owner can do this."""
        return call_document_api(
            ctx,
            "POST",
            f"/mcp/documents/{quote(document_id, safe='')}/members",
            payload={"email": email},
        )

    @mcp.tool()
    def remove_document_member(
        ctx: Context, document_id: str, member_user_id: str
    ) -> str:
        """Remove a member from a document; only its owner can do this."""
        return call_document_api(
            ctx,
            "DELETE",
            f"/mcp/documents/{quote(document_id, safe='')}/members",
            payload={"id": member_user_id},
        )

    @mcp.tool()
    def regenerate_document_key(ctx: Context, document_id: str) -> str:
        """Generate a new document key; only its owner can do this."""
        return call_document_api(
            ctx,
            "POST",
            f"/mcp/documents/{quote(document_id, safe='')}/key",
        )
