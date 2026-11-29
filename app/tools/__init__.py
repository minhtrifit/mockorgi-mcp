from mcp.server.fastmcp import FastMCP

from app.tools.auth import register as register_auth_tools
from app.tools.main import register as register_main_tools


def register_tools(mcp: FastMCP) -> None:
    register_main_tools(mcp)
    register_auth_tools(mcp)
