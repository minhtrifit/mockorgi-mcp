import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.config import settings


def check_server_connection(token: str) -> str:
    endpoint = f"{settings.API_BASE_URL.rstrip('/')}/mcp"
    request = Request(
        endpoint,
        headers={
            "user-mcp-safe-key": token,
            "Accept": "application/json",
        },
        method="GET",
    )

    try:
        with urlopen(request, timeout=5) as response:
            if not 200 <= response.status < 300:
                return f"Mockorgi server returned HTTP {response.status}."

            try:
                payload = json.loads(response.read().decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return "Mockorgi server returned an invalid JSON response."

            user_info = payload.get("data") if isinstance(payload, dict) else None
            if (
                not isinstance(payload, dict)
                or payload.get("success") is not True
                or not isinstance(user_info, dict)
                or not isinstance(user_info.get("username"), str)
                or not isinstance(user_info.get("email"), str)
                or not isinstance(user_info.get("scopes"), list)
                or not all(isinstance(scope, str) for scope in user_info["scopes"])
            ):
                return "Mockorgi server response did not contain authenticated user details."

            scopes = ", ".join(user_info["scopes"]) or "(none)"
            return (
                "Connected to the Mockorgi server; APP_AUTH_TOKEN is valid.\n"
                f"Username: {user_info['username']}\n"
                f"Email: {user_info['email']}\n"
                f"Scopes: {scopes}"
            )
    except HTTPError as error:
        if error.code == 401:
            return "Authentication failed: APP_AUTH_TOKEN is invalid or expired."
        if error.code == 403:
            return "Authentication failed: APP_AUTH_TOKEN is not authorized."
        return f"Mockorgi server returned HTTP {error.code}."
    except TimeoutError:
        return "Timed out while connecting to the Mockorgi server."
    except URLError:
        return "Could not connect to the Mockorgi server."
