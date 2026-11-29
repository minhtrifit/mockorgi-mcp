from mcp.server.fastmcp import Context, FastMCP

from app.services.main import _get_user_safe_key, check_server_connection
from app.tools.apis import register_api_tools
from app.tools.documents import register_document_tools


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def check_connection(ctx: Context) -> str:
        """Check the authenticated connection to the Mockorgi server."""

        try:
            user_safe_key = _get_user_safe_key(ctx)
        except RuntimeError as error:
            return str(error)

        return check_server_connection(user_safe_key)

    register_document_tools(mcp)
    register_api_tools(mcp)
