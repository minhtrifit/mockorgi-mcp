# Mockorgi MCP

A reusable Mockorgi MCP Server built with Python,
FastMCP, Docker and Docker Compose.

## Table of Contents

- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Setup Environment](#setup-environment)
  - [Install Dependencies](#install-dependencies)
  - [Lint and Format](#lint-and-format)
  - [Run Development Server Directly (No Auto-Reload)](#run-development-server-directly-no-auto-reload)
  - [Run Development Server with Auto-Reload](#run-development-server-with-auto-reload)
  - [Run with Docker](#run-with-docker)
- [MCP Server Endpoint](#mcp-server-endpoint)
  - [Endpoint Configuration](#endpoint-configuration)
  - [Connection Information](#connection-information)
  - [Test Connection](#test-connection)
  - [MCP Tools and Permissions](#mcp-tools-and-permissions)
- [GitHub Copilot CLI Integration](#github-copilot-cli-integration)
- [Claude Desktop Integration](#claude-desktop-integration)
  - [1. Requirements](#1-requirements)
  - [2. Start MCP Server](#2-start-mcp-server)
  - [3. Configure Claude Desktop](#3-configure-claude-desktop)
  - [4. Restart Claude Desktop](#4-restart-claude-desktop)
  - [5. Test Connection](#5-test-connection)
  - [6. Troubleshooting](#6-troubleshooting)

## Tech Stack

- Python 3.12
- MCP Python SDK
- FastMCP
- python-dotenv
- watchfiles (development auto-reload)
- poethepoet (development task runner)
- Docker
- Docker Compose

## Getting Started

### Setup Environment

```console
cp .env.example .env
```

### Install Dependencies

```console
python -m venv venv
```

# Windows

```console
venv\Scripts\activate
```

# Linux / macOS

```console
source venv/bin/activate
```

```console
python -m pip install -r requirements-dev.txt
```

### Lint and Format

Lint and format the Python code:

```console
ruff format .
ruff check .
```

### Run Development Server Directly (No Auto-Reload)

```console
python -m app.server
```

Restart the process manually after changing code.

### Run Development Server with Auto-Reload

```console
poe dev
```

`poe dev` starts the server with auto-reload. Auto-reload is for local development. Docker uses the production dependencies and starts the server without a file watcher.

### Run with Docker

```console
docker compose up -d --build
```

## MCP Server Endpoint

After starting the MCP Server, it will be available at:

| Environment | URL                           |
| ----------- | ----------------------------- |
| Local       | `http://localhost:8080/mcp`   |
| Docker      | `http://localhost:8080/mcp`   |
| Production  | `https://your-domain.com/mcp` |

### Endpoint Configuration

The MCP endpoint is configured through environment variables:

```env
MCP_HOST=0.0.0.0
MCP_PORT=8080
MCP_TRANSPORT=streamable-http
```

### Connection Information

| Property     | Value             |
| ------------ | ----------------- |
| Transport    | Streamable HTTP   |
| Endpoint     | `/mcp`            |
| HTTP Method  | POST, GET, DELETE |
| Default Port | 8080              |

Set `API_BASE_URL` in the MCP server's `.env` to the base URL of
`mockorgi-server` (for example, `http://localhost:5000`). The `check_connection`
tool forwards the `APP_AUTH_TOKEN` received from the MCP client to the server's
`GET /mcp` endpoint in the `user-mcp-safe-key` header. The server endpoint
returns success only when the token is valid. When running the MCP server in
Docker, set `API_BASE_URL` to a server address reachable from that container;
`localhost` inside the container points to the container itself.

### Test Connection

Use MCP Inspector to connect to the MCP server:

```bash
npx @modelcontextprotocol/inspector
```

Connection URL:

```text
http://localhost:8080/mcp
```

Call the `check_connection` tool with a valid `APP_AUTH_TOKEN` configured as
shown below. It reports whether the token was accepted by `mockorgi-server`.

### MCP Tools and Permissions

| STT | Tool                      | Category | Purpose                                                           | Permission                              | Required PAT scopes                      |
| --- | ------------------------- | -------- | ----------------------------------------------------------------- | --------------------------------------- | ---------------------------------------- |
| 1   | `check_connection`        | Auth     | Validate the PAT and return account information                   | Authenticated user                      | Valid PAT                                |
| 2   | `list_documents`          | Document | List documents the caller owns or has joined                      | OWNER or MEMBER                         | `document:read`, `document:members:read` |
| 3   | `get_document`            | Document | Get a joined document and its member details                      | OWNER or MEMBER                         | `document:read`, `document:members:read` |
| 4   | `get_document_join`       | Document | Get the caller's membership and usage                             | OWNER or MEMBER                         | `document:read`                          |
| 5   | `list_document_members`   | Document | List members of a joined document                                 | OWNER or MEMBER                         | `document:read`, `document:members:read` |
| 6   | `create_document`         | Document | Create a document; the caller becomes OWNER and plan limits apply | Authenticated user                      | `document:create`                        |
| 7   | `update_document`         | Document | Update a document                                                 | OWNER only                              | `document:update`                        |
| 8   | `delete_document`         | Document | Delete a document                                                 | OWNER only                              | `document:delete`                        |
| 9   | `add_document_member`     | Document | Add a member; member plan limit applies                           | OWNER only                              | `document:members:manage`                |
| 10  | `remove_document_member`  | Document | Remove a member                                                   | OWNER only                              | `document:members:manage`                |
| 11  | `regenerate_document_key` | Document | Generate a new key                                                | OWNER only                              | `document:update`                        |
| 12  | `list_apis`               | API      | List APIs in a document                                           | OWNER or MEMBER                         | `api:read`                               |
| 13  | `get_api`                 | API      | Get API details in a document                                     | OWNER or MEMBER                         | `api:read`                               |
| 14  | `get_api_curl`            | API      | Generate cURL; defaults to the first response unless selected     | OWNER or MEMBER                         | `api:read`                               |
| 15  | `search_apis`             | API      | Search APIs across joined documents                               | OWNER or MEMBER                         | `api:read`                               |
| 16  | `create_api`              | API      | Create an API; document plan limits apply                         | OWNER or MEMBER                         | `api:create`                             |
| 17  | `create_multiple_apis`    | API      | Create multiple APIs; document plan limits apply                  | OWNER or MEMBER                         | `api:create`                             |
| 18  | `duplicate_api`           | API      | Duplicate an API; document plan limits apply                      | OWNER or MEMBER                         | `api:create`                             |
| 19  | `update_api`              | API      | Update an API                                                     | OWNER or MEMBER                         | `api:update`                             |
| 20  | `delete_api`              | API      | Delete an API                                                     | OWNER or API creator who remains joined | `api:delete`                             |

API tools are served under `/mcp/apis`. Role, membership, PAT scope, and plan
checks are enforced by `mockorgi-server`; the MCP tool descriptions do not
replace server-side authorization. The file-upload `generate-mock` endpoint is
not exposed as an MCP tool.

## GitHub Copilot CLI Integration

### 1. Create `.mcp.json`

Create `.mcp.json` in the project folder where you plan to run Copilot CLI.
Start Copilot CLI from that folder so it can load the project's MCP settings.

### 2. Add the MCP server configuration

Add this configuration to `.mcp.json`:

```json
{
  "mcpServers": {
    "mockorgi-mcp": {
      "type": "local",
      "url": "http://localhost:8080/mcp",
      "headers": {
        "user-mcp-safe-key": "replace-with-a-server-issued-token"
      },
      "tools": ["*"]
    }
  }
}
```

Replace `replace-with-a-server-issued-token` with a valid Mockorgi Personal
Access Token (PAT). Keep the PAT private and do not commit a real token to the
repository.

### 3. Run Copilot CLI

Make sure the MCP server is already running at `http://localhost:8080/mcp`.
The configuration connects Copilot CLI to the server; it does not start the
server. If needed, start it using the steps in [Run with Docker](#run-with-docker).
Then, in a terminal opened at the project folder containing `.mcp.json`, run:

```powershell
copilot
```

If prompted, trust the project folder and sign in to GitHub. In Copilot CLI,
use `/mcp` to check the server status, then call `check_connection` to verify
the Mockorgi PAT. The PAT must have the scopes required by the tools you use;
see [MCP Tools and Permissions](#mcp-tools-and-permissions).

## Claude Desktop Integration

You can connect Mockorgi MCP to Claude Desktop using `mcp-remote`.

### 1. Requirements

Make sure Node.js and npm are installed:

```bash
node -v
npm -v
```

### 2. Start MCP Server

Run the MCP Server locally or using Docker Compose:

```bash
docker compose up -d --build
```

MCP Endpoint:

```text
http://localhost:8080/mcp
```

### 3. Configure Claude Desktop

Open Claude Desktop configuration file:

**Windows:**

```text
%APPDATA%\Claude\claude_desktop_config.json
```

Or open it using PowerShell:

```powershell
notepad "$env:APPDATA\Claude\claude_desktop_config.json"
```

Add the following configuration:

```json
{
  "mcpServers": {
    "mockorgi-mcp": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "http://localhost:8080/mcp",
        "--allow-http",
        "--header",
        "user-mcp-safe-key:${APP_AUTH_TOKEN}"
      ],
      "env": {
        "APP_AUTH_TOKEN": "replace-with-a-server-issued-token"
      }
    }
  }
}
```

`APP_AUTH_TOKEN` must be a valid Personal Access Token (PAT) issued by the
application. Configure it as follows:

```json
"env": {
  "APP_AUTH_TOKEN": "replace-with-a-server-issued-token"
}
```

The request header sent to the MCP Server will be:

```text
user-mcp-safe-key: replace-with-a-server-issued-token
```

You may place the key directly in `args` instead:

```json
"args": [
  "-y",
  "mcp-remote",
  "http://localhost:8080/mcp",
  "--allow-http",
  "--header",
  "user-mcp-safe-key:replace-with-a-server-issued-token"
]
```

However, the `env` or `--header-file` approach keeps the key out of command
arguments. To use a header file:

```json
"args": [
  "-y",
  "mcp-remote",
  "http://localhost:8080/mcp",
  "--allow-http",
  "--header-file",
  "C:\\Users\\YourName\\.config\\mockorgi-mcp-headers.txt"
]
```

The file content is:

```text
user-mcp-safe-key: replace-with-a-server-issued-token
```

If you already have other MCP servers configured, add `mockorgi-mcp` inside the existing `mcpServers` object instead of replacing the entire configuration.

### 4. Restart Claude Desktop

1. Save `claude_desktop_config.json`.
2. Completely close Claude Desktop.
3. Open Claude Desktop again.
4. Navigate to Settings → Developer.
5. Verify that `mockorgi-mcp` is connected.

### 5. Test Connection

Try asking Claude:

```text
Use the mockorgi-mcp check_connection tool to verify the server connection.
```

Expected response when connected:

```text
Connected to the Mockorgi server; APP_AUTH_TOKEN is valid.
Username: example-user
Email: user@example.com
Scopes: document:read, api:read
```

### 6. Troubleshooting

If Claude Desktop cannot connect:

- Make sure the MCP Server is running.
- Verify that `http://localhost:8080/mcp` is accessible.
- Check that Node.js and npm are installed.
- Make sure `mcp-remote` can be executed through `npx`.
- Check Claude Desktop logs.

Claude Desktop logs location on Windows:

```text
%APPDATA%\Claude\logs\
```

**Note:**

- `mcp-remote` bridges Claude Desktop's STDIO connection to the MCP Server's Streamable HTTP endpoint.
- `--allow-http` is used for local development over HTTP.
- For production deployments, use HTTPS instead of HTTP.
