import logging

from mcp.server.fastmcp import FastMCP

from app.config import settings
from app.tools import register_tools

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s - %(levelname)s - %(message)s",
)

mcp = FastMCP(
    settings.APP_NAME,
    host=settings.MCP_HOST,
    port=settings.MCP_PORT,
    stateless_http=True,
    json_response=True,
)

register_tools(mcp)


def main():
    logging.info(
        "Starting %s at %s:%s", settings.APP_NAME, settings.MCP_HOST, settings.MCP_PORT
    )

    mcp.run(transport=settings.MCP_TRANSPORT)


if __name__ == "__main__":
    main()
