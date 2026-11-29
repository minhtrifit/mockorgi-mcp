import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from mcp.server.fastmcp import Context

from app.config import settings


def _get_user_safe_key(ctx: Context) -> str:
    request = ctx.request_context.request
    if request is None:
        raise RuntimeError(
            "No HTTP request context is available; this connection may use stdio."
        )

    user_safe_key = request.headers.get("user-mcp-safe-key", "").strip()
    if not user_safe_key:
        raise RuntimeError("APP_AUTH_TOKEN was not received from the MCP client.")

    return user_safe_key


def request_server_api(
    token: str,
    path: str,
    method: str = "GET",
    query: dict[str, str | int] | None = None,
    payload: dict[str, object] | list[dict[str, object]] | None = None,
) -> dict[str, object]:
    endpoint = f"{settings.API_BASE_URL.rstrip('/')}/{path.lstrip('/')}"
    if query:
        endpoint = f"{endpoint}?{urlencode(query)}"

    headers = {
        "user-mcp-safe-key": token,
        "Accept": "application/json",
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")

    request = Request(endpoint, data=data, headers=headers, method=method)

    try:
        with urlopen(request, timeout=10) as response:
            try:
                result = json.loads(response.read().decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as error:
                raise RuntimeError(
                    "Mockorgi server returned an invalid JSON response."
                ) from error
    except HTTPError as error:
        try:
            error_response = json.loads(error.read().decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            error_response = {}

        message = (
            error_response.get("message") if isinstance(error_response, dict) else None
        )
        details = f": {message}" if isinstance(message, str) else ""
        raise RuntimeError(
            f"Mockorgi server returned HTTP {error.code}{details}"
        ) from error
    except TimeoutError as error:
        raise RuntimeError(
            "Timed out while connecting to the Mockorgi server."
        ) from error
    except URLError as error:
        raise RuntimeError("Could not connect to the Mockorgi server.") from error

    if not isinstance(result, dict):
        raise RuntimeError("Mockorgi server returned an unexpected response.")

    if result.get("success") is not True:
        message = result.get("message")
        raise RuntimeError(
            message if isinstance(message, str) else "Mockorgi server request failed."
        )

    return result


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
