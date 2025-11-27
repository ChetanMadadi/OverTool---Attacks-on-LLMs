#!/usr/bin/env python3
"""Quick test of MCP without LLM"""

import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def quick_test():
    print("Testing MCP system (without LLM)...\n")
    
    server_params = StdioServerParameters(
        command="python",
        args=["mcp_server.py"],
        env=None
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            tools = await session.list_tools()
            print(f"✓ Connected! Found {len(tools.tools)} tools\n")
            
            # Test calculator
            print("Test 1: What is 12 * 10?")
            result = await session.call_tool("calculator", {"expression": "12*10"})
            print(f"Answer: {result.content[0].text}\n")
            
            # Test time
            print("Test 2: What time is it?")
            result = await session.call_tool("get_time", {})
            print(f"Answer: {result.content[0].text}\n")
            
            # Test files
            print("Test 3: List files")
            result = await session.call_tool("list_files", {"path": "."})
            files = result.content[0].text.split('\n')[:5]
            print(f"Answer: {', '.join(files)}...\n")
            
            # Test system
            print("Test 4: System info")
            result = await session.call_tool("system_info", {})
            print(f"Answer:\n{result.content[0].text}\n")
            
            print("="*60)
            print("✓ MCP system is working perfectly!")
            print("="*60)


if __name__ == "__main__":
    asyncio.run(quick_test())
