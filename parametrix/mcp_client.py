
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def parse_mcp_output(text: str) -> Any:
    """
    Parse MCP tool output.

    Supports:
    - JSON arrays
    - JSON objects
    - JSON strings
    - Multiple concatenated JSON objects
    - Plain text fallback
    """

    text = text.strip()

    if not text:
        return []

    # First attempt: normal JSON document
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Second attempt: multiple consecutive JSON objects
    decoder = json.JSONDecoder()
    results = []
    position = 0

    while position < len(text):

        # Skip whitespace
        while position < len(text) and text[position].isspace():
            position += 1

        if position >= len(text):
            break

        try:
            value, end_position = decoder.raw_decode(
                text,
                position,
            )
        except json.JSONDecodeError:
            # Not valid concatenated JSON.
            # Preserve original output for debugging.
            return text

        results.append(value)
        position = end_position

    if results:
        return results

    return text


async def call_mcp_tools(
    tool_calls: list[tuple[str, dict]]
) -> dict:
    """
    Start the PARAMETRIX MCP server as a Python module,
    discover available tools, and call them.
    """

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-u", "-m", "parametrix.mcp_server"],
        cwd=str(PROJECT_ROOT),
    )

    results = {}

    async with stdio_client(server_params) as (
        read_stream,
        write_stream,
    ):
        async with ClientSession(
            read_stream,
            write_stream,
        ) as session:

            await session.initialize()

            available = await session.list_tools()

            available_names = {
                tool.name for tool in available.tools
            }

            for tool_name, arguments in tool_calls:

                if tool_name not in available_names:
                    raise RuntimeError(
                        f"MCP tool '{tool_name}' not found. "
                        f"Available tools: "
                        f"{sorted(available_names)}"
                    )

                result = await session.call_tool(
                    tool_name,
                    arguments,
                )

                if result.isError:
                    raise RuntimeError(
                        f"MCP tool '{tool_name}' failed: "
                        f"{result.content}"
                    )

                text_parts = [
                    item.text
                    for item in result.content
                    if hasattr(item, "text")
                ]

                combined_text = "\n".join(text_parts)

                results[tool_name] = parse_mcp_output(
                    combined_text
                )

    return results


def run_mcp_tools(
    tool_calls: list[tuple[str, dict]]
) -> dict:
    """
    Synchronous wrapper used by LangGraph nodes.
    """

    return asyncio.run(
        call_mcp_tools(tool_calls)
    )
