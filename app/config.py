import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "Mockorgi MCP")

    APP_ENV: str = os.getenv("APP_ENV", "development")

    MCP_HOST: str = os.getenv("MCP_HOST", "0.0.0.0")
    MCP_PORT: int = int(os.getenv("MCP_PORT", "8080"))

    MCP_TRANSPORT: str = os.getenv("MCP_TRANSPORT", "streamable-http")

    API_BASE_URL: str = os.getenv("API_BASE_URL", "http://localhost:5000")

    API_KEY: str = os.getenv("API_KEY", "")

    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
