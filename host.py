import argparse
import asyncio
import json
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def load_config(path: str):
    return json.loads(Path(path).read_text())


async def with_stdio_session(server_cfg, coro):
    params = StdioServerParameters(
        command=server_cfg['command'],
        args=server_cfg.get('args', []),
        env=server_cfg.get('env'),
    )
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            return await coro(session)


async def list_tools(server_cfg):
    async def run(session):
        result = await session.list_tools()
        return [
            {
                'name': tool.name,
                'description': tool.description,
                'inputSchema': tool.inputSchema,
            }
            for tool in result.tools
        ]

    return await with_stdio_session(server_cfg, run)


async def call_tool(server_cfg, tool_name, arguments):
    async def run(session):
        return await session.call_tool(tool_name, arguments)

    return await with_stdio_session(server_cfg, run)


async def main():
    base_dir = Path(__file__).resolve().parent

    parser = argparse.ArgumentParser(description='Tiny local MCP host wrapper')
    parser.add_argument('--config', default=str(base_dir / 'mcp_servers.json'))
    sub = parser.add_subparsers(dest='cmd', required=True)

    sub.add_parser('servers')

    p_tools = sub.add_parser('tools')
    p_tools.add_argument('server')

    p_call = sub.add_parser('call')
    p_call.add_argument('server')
    p_call.add_argument('tool')
    p_call.add_argument('arguments_json', help='JSON object for tool arguments')

    args = parser.parse_args()
    cfg = load_config(args.config)
    servers = cfg['servers']

    if args.cmd == 'servers':
        print(json.dumps(sorted(servers.keys()), indent=2))
        return

    if args.server not in servers:
        raise SystemExit(f'Unknown server: {args.server}')

    server_cfg = servers[args.server]
    if server_cfg.get('transport') != 'stdio':
        raise SystemExit('This demo wrapper currently supports stdio servers only')

    if args.cmd == 'tools':
        tools = await list_tools(server_cfg)
        print(json.dumps(tools, indent=2))
        return

    if args.cmd == 'call':
        arguments = json.loads(args.arguments_json)
        result = await call_tool(server_cfg, args.tool, arguments)
        print(result.model_dump_json(indent=2))
        return


if __name__ == '__main__':
    asyncio.run(main())
