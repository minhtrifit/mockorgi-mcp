from mcp.server.fastmcp import Context, FastMCP

from app.services.main import check_server_connection


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def check_connection(ctx: Context) -> str:
        """Check the authenticated connection to the Mockorgi server."""

        request = ctx.request_context.request
        if request is None:
            return (
                "No HTTP request context is available; this connection may use stdio."
            )

        user_safe_key = request.headers.get("user-mcp-safe-key", "").strip()
        if not user_safe_key:
            return "APP_AUTH_TOKEN was not received from the MCP client."

        return check_server_connection(user_safe_key)
