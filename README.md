# MCP Demo

This directory is a minimal local MCP playground.

It demonstrates three separate ideas:

1. an **MCP server** exposing tools
2. a **direct MCP client** connecting to that server
3. a tiny **host-style wrapper** that loads server config, connects to an MCP server, lists tools, and calls tools

The goal is educational:

- understand what an MCP server is
- understand what an MCP client does
- understand what a simple "MCP host" looks like without relying on a product like Claude Code or any Codex feature

## Directory Layout

- [server.py](/Users/mathieu/datashare/2060io/mcp-demo/server.py)
  - MCP server exposing two tools:
    - `add(a, b)`
    - `multiply(a, b)`
- [client.py](/Users/mathieu/datashare/2060io/mcp-demo/client.py)
  - direct MCP client demo
  - connects straight to `server.py` over `stdio`
- [host.py](/Users/mathieu/datashare/2060io/mcp-demo/host.py)
  - tiny MCP host wrapper
  - reads a config file, connects to a named MCP server, lists tools, and calls tools
- [mcp_servers.json](/Users/mathieu/datashare/2060io/mcp-demo/mcp_servers.json)
  - host configuration
  - currently defines one server named `math`

## Conceptual Model

This demo uses the following shape:

```text
client.py or host.py
-> MCP client session
-> stdio transport
-> server.py
-> tools
```

The transport used here is `stdio`, which means:

- the client starts the server as a subprocess
- the client and server exchange MCP messages over standard input/output

This is one of the most common local-development MCP setups.

## Requirements

- `uv`
- Python 3

Check them:

```bash
command -v uv
python3 --version
```

## What `uv run --with mcp ...` Means

If this part feels unfamiliar, this is likely the main knowledge gap.

This command:

```bash
uv run --with mcp python host.py servers
```

means:

1. create or reuse a uv-managed Python environment
2. make the `mcp` Python package available in that environment
3. run:
   ```bash
   python host.py servers
   ```

So `uv run --with mcp ...` is a concise alternative to:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install mcp
python host.py servers
```

It is useful for demos because you do not have to manually manage a local virtual environment.

## Quick Start

Change into this directory:

```bash
cd /Users/mathieu/datashare/2060io/mcp-demo
```

## Part 1: Direct MCP Client Demo

Run:

```bash
uv run --with mcp python client.py
```

What `client.py` does:

1. builds a `StdioServerParameters` object pointing at `server.py`
2. starts the server over `stdio`
3. initializes an MCP session
4. asks the server for its tools
5. calls the `add` tool with `a=2`, `b=3`

Expected output shape:

```text
Tools exposed by server: ['add', 'multiply']
Result from add(2, 3): ...
```

This is the simplest possible "client talks to server" example.

## Part 2: Host-Style Wrapper Demo

`host.py` is closer to what an MCP host product does at a basic level.

It does not hardcode one server directly. Instead it:

1. reads [mcp_servers.json](/Users/mathieu/datashare/2060io/mcp-demo/mcp_servers.json)
2. selects a named server
3. opens an MCP session to that server
4. performs commands like:
   - list available configured servers
   - list tools for a named server
   - call a tool on a named server

### List configured servers

Run:

```bash
uv run --with mcp python host.py servers
```

Expected output:

```json
[
  "math"
]
```

This means the host sees one configured MCP server named `math`.

### List tools from the `math` server

Run:

```bash
uv run --with mcp python host.py tools math
```

Expected output shape:

```json
[
  {
    "name": "add",
    "description": "Add two integers.",
    "inputSchema": { ... }
  },
  {
    "name": "multiply",
    "description": "Multiply two integers.",
    "inputSchema": { ... }
  }
]
```

This is useful because it shows what the host learns from the MCP server:

- tool names
- tool descriptions
- tool input schemas

### Call the `add` tool

Run:

```bash
uv run --with mcp python host.py call math add '{"a": 7, "b": 5}'
```

Expected output shape:

```json
{
  "content": [
    {
      "type": "text",
      "text": "12"
    }
  ],
  "structuredContent": {
    "result": 12
  },
  "isError": false
}
```

### Call the `multiply` tool

Run:

```bash
uv run --with mcp python host.py call math multiply '{"a": 7, "b": 6}'
```

Expected output:

```json
{
  "structuredContent": {
    "result": 42
  }
}
```

## What Each File Is Doing

### `server.py`

This file creates a local MCP server using:

```python
from mcp.server.fastmcp import FastMCP
```

It registers two tools:

- `add`
- `multiply`

Then it runs the server with:

```python
mcp.run()
```

That makes the file behave as an MCP server process.

### `client.py`

This is a direct MCP client.

It imports:

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
```

Then it:

- starts the server
- opens a client session
- initializes the session
- lists tools
- calls one tool

This is the simplest end-to-end MCP example in the directory.

### `host.py`

This is a tiny host-style wrapper.

Think of it as the minimum skeleton of an MCP host:

- load configured MCP servers
- choose one
- inspect its tools
- call one

It currently supports:

- `servers`
- `tools <server>`
- `call <server> <tool> <json-args>`

It only supports `stdio` transport in this demo.

### `mcp_servers.json`

This file tells `host.py` how to start MCP servers.

Current content:

- one server called `math`
- transport `stdio`
- command:
  - `uv run --with mcp python /Users/mathieu/datashare/2060io/mcp-demo/server.py`

That means when you ask the host to talk to `math`, it starts `server.py` as a subprocess.

## How To Add Another MCP Server

If you want to extend the demo, the easiest next step is:

1. create another server file, for example:
   - `server_strings.py`
2. add tools to it
3. register it in `mcp_servers.json`

Example config shape:

```json
{
  "servers": {
    "math": {
      "transport": "stdio",
      "command": "uv",
      "args": ["run", "--with", "mcp", "python", "/Users/mathieu/datashare/2060io/mcp-demo/server.py"]
    },
    "strings": {
      "transport": "stdio",
      "command": "uv",
      "args": ["run", "--with", "mcp", "python", "/Users/mathieu/datashare/2060io/mcp-demo/server_strings.py"]
    }
  }
}
```

Then you could run:

```bash
uv run --with mcp python host.py servers
uv run --with mcp python host.py tools strings
```

## Why This Matters

This directory demonstrates that an MCP host is not magical.

At minimum, an MCP host is just:

1. a registry/config of MCP servers
2. a way to connect to them
3. a way to list capabilities
4. a way to call capabilities

Products like Claude Code add more on top of that:

- approvals
- UX
- session management
- richer routing
- auth integration
- model/tool orchestration

But the core mechanism is already visible here.

## Next Logical Extensions

If you want to keep extending this demo, the natural next steps are:

1. add multiple MCP servers
2. add an approval step before tool execution
3. add HTTP transport support
4. put an LLM loop on top of `host.py`
5. experiment with putting a Verana / VS Agent trust layer in front of the MCP access path

## Troubleshooting

If `uv run --with mcp ...` fails:

1. check `uv` is installed:
   ```bash
   command -v uv
   ```
2. check Python works:
   ```bash
   python3 --version
   ```
3. rerun from this directory:
   ```bash
   cd /Users/mathieu/datashare/2060io/mcp-demo
   ```

If `host.py` says unknown server:

- inspect:
  - [mcp_servers.json](/Users/mathieu/datashare/2060io/mcp-demo/mcp_servers.json)

If you want to inspect the code directly:

- [server.py](/Users/mathieu/datashare/2060io/mcp-demo/server.py)
- [client.py](/Users/mathieu/datashare/2060io/mcp-demo/client.py)
- [host.py](/Users/mathieu/datashare/2060io/mcp-demo/host.py)
