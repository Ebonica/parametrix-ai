
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


SERVER_PATH = Path(__file__).resolve().parent / "mcp_server.py"


async def call_mcp_tools(tool_calls: list[tuple[str, dict]]) -> dict:
    """
    Start the local MCP server, discover its tools,
    and execute requested tools through the MCP protocol.
    """
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-u", str(SERVER_PATH)],
    )

    results = {}

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            available = await session.list_tools()
            available_names = {tool.name for tool in available.tools}

            for tool_name, arguments in tool_calls:
                if tool_name not in available_names:
                    raise RuntimeError(
                        f"MCP tool '{tool_name}' was not found. "
                        f"Available tools: {sorted(available_names)}"
                    )

                result = await session.call_tool(tool_name, arguments)

                if result.isError:
                    raise RuntimeError(
                        f"MCP tool '{tool_name}' returned an error."
                    )

                text_parts = [
                    item.text
                    for item in result.content
                    if hasattr(item, "text")
                ]

                if not text_parts:
                    raise RuntimeError(
                        f"MCP tool '{tool_name}' returned no text result."
                    )

                combined_text = "\n".join(text_parts)

                try:
                    results[tool_name] = json.loads(combined_text)
                except json.JSONDecodeError:
                    results[tool_name] = combined_text

    return results


def run_mcp_tools(tool_calls: list[tuple[str, dict]]) -> dict:
    """Synchronous entry point used by the LangGraph workflow."""
    return asyncio.run(call_mcp_tools(tool_calls))
