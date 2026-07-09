"""Smoke test: spawn the server over stdio, list tools, call a few.

    python test_client.py
"""

import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=["server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            names = [t.name for t in tools.tools]
            print(f"tools ({len(names)}): {names}")
            assert len(names) == 8, "expected 8 tools"

            result = await session.call_tool("get_accounts", {})
            accounts = json.loads(result.content[0].text)
            print(f"net_worth: {accounts['net_worth']}")

            result = await session.call_tool("analyze_spending", {"months": 2})
            spending = json.loads(result.content[0].text)
            print(f"months analyzed: {spending['months_analyzed']}")

            result = await session.call_tool(
                "set_bill_reminder", {"bill_name": "Car Insurance", "days_before": 3}
            )
            reminder = json.loads(result.content[0].text)
            print(f"reminder set: {reminder}")
            assert reminder["ok"] is True

            print("ALL CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
