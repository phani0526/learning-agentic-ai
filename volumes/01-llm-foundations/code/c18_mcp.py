"""MCP: one server, used by any agent. Tested with the official Python SDK (mcp 2.x).

Run as a server:  python c18_mcp.py serve
Run the test:     python c18_mcp.py      (launches the server over stdio)
"""

import asyncio
import sys

from mcp import Client, StdioServerParameters
from mcp.server.mcpserver import MCPServer

# region: server
mcp = MCPServer("orders")

ORDERS = {"A-1001": {"status": "shipped", "eta": "2026-12-02"}}


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Look up an order's status by its ID, e.g. A-1001."""
    return ORDERS.get(order_id, {"error": f"unknown order {order_id}"})


@mcp.resource("policy://refunds")
def refund_policy() -> str:
    """The refund policy, for the model to read."""
    return "Refunds within 30 days of delivery."
# endregion


# region: client
def to_openai_tool(t) -> dict:
    """MCP tool -> the function-calling schema an LLM API expects."""
    return {"type": "function", "function": {
        "name": t.name, "description": t.description or "",
        "parameters": t.input_schema}}


async def demo() -> None:
    server = StdioServerParameters(command=sys.executable,
                                   args=[__file__, "serve"])
    async with Client(server) as client:              # spawns the server
        tools = (await client.list_tools()).tools
        print([to_openai_tool(t)["function"]["name"] for t in tools])
        print(tools[0].input_schema["required"])
        res = await client.call_tool("get_order", {"order_id": "A-1001"})
        print(res.is_error, res.content[0].text)
# endregion


def _tests() -> None:
    asyncio.run(demo())

    async def in_process() -> None:
        async with Client(mcp) as client:            # no subprocess: for tests
            res = await client.call_tool("get_order", {"order_id": "Z-9"})
            assert "unknown order" in res.content[0].text
            bad = await client.call_tool("get_order", {})
            assert bad.is_error                       # schema enforced
            r = await client.read_resource("policy://refunds")
            assert "30 days" in r.contents[0].text
    asyncio.run(in_process())
    print("c18 ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["serve"]:
        mcp.run(transport="stdio")
    else:
        _tests()
