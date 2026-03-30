import asyncio
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

BASE_DIR = Path(__file__).resolve().parent
SERVER_PATH = BASE_DIR / 'server.py'


async def main():
    server_params = StdioServerParameters(
        command='uv',
        args=['run', '--with', 'mcp', 'python', str(SERVER_PATH)],
        env=None,
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            print('Tools exposed by server:', [tool.name for tool in tools_result.tools])
            result = await session.call_tool('add', {'a': 2, 'b': 3})
            print('Result from add(2, 3):', result)


if __name__ == '__main__':
    asyncio.run(main())
