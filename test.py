"""
Test script for Google Docs MCP Server.
Run this to verify the server and all tools are working correctly.
"""

import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test_server():
    print("=" * 50)
    print("  Google Docs MCP Server - Test Runner")
    print("=" * 50)

    # Point to our server
    server_params = StdioServerParameters(
        command="python",
        args=["server.py"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            # Step 1: Initialize the connection
            await session.initialize()
            print("\n✅ Server connected successfully!\n")

            # Step 2: List all available tools
            tools_response = await session.list_tools()
            tools = tools_response.tools

            print(f"🛠️  Available tools ({len(tools)} found):")
            for tool in tools:
                print(f"   - {tool.name}: {tool.description}")

            print("\n" + "=" * 50)
            print("  Running Tool Tests")
            print("=" * 50)

            # Step 3: Test list_documents
            print("\n📂 TEST: list_documents")
            print("-" * 30)
            try:
                result = await session.call_tool("list_documents", {"max_results": 5})
                print(result.content[0].text)
            except Exception as e:
                print(f"❌ Error: {e}")

            # Step 4: Test search_documents
            print("\n🔍 TEST: search_documents")
            print("-" * 30)
            try:
                result = await session.call_tool("search_documents", {
                    "query": "test",
                    "max_results": 3
                })
                print(result.content[0].text)
            except Exception as e:
                print(f"❌ Error: {e}")

            print("\n" + "=" * 50)
            print("  Test Complete!")
            print("=" * 50)
            print("\n💡 To test other tools, edit test.py and add:")
            print("   - read_document  → needs a real document ID")
            print("   - create_document → will create a real doc!")
            print("   - edit_document  → needs a real document ID")


if __name__ == "__main__":
    asyncio.run(test_server())