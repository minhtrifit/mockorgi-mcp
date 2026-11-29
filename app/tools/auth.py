from mcp.server.fastmcp import Context, FastMCP


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def check_auth_header(ctx: Context) -> str:
        """Check whether the MCP request included a user-mcp-safe-key token."""
        request = ctx.request_context.request
        if request is None:
            return (
                "No HTTP request context is available; this connection may use stdio."
            )

        user_token = request.headers.get("user-mcp-safe-key", "")
        if not user_token.strip():
            return "No user-mcp-safe-key header was received."

        return "user-mcp-safe-key header received with a non-empty token. This confirms delivery only; it does not validate the token."
