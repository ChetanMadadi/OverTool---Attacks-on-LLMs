#!/usr/bin/env python3
"""MCP Client that connects LLM with MCP server tools"""

import asyncio
import re
from typing import Optional

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from llm_handler import LocalLLM


class MCPClient:
    def __init__(self):
        print("Loading Qwen2.5 1.5B model (this takes ~30 seconds on CPU)...")
        self.llm = LocalLLM()
        print("✓ Model loaded!")
        self.session: Optional[ClientSession] = None
        self.available_tools = []
    
    async def connect_and_run(self):
        """Connect to MCP server and run interactive loop"""
        print("\nConnecting to MCP server...")
        
        server_params = StdioServerParameters(
            command="python",
            args=["mcp_server.py"],
            env=None
        )
        
        # Use async context managers properly - this is the key!
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                self.session = session
                
                # Initialize session
                await session.initialize()
                
                # Get available tools
                tools_result = await session.list_tools()
                self.available_tools = tools_result.tools
                
                print(f"✓ Connected! Available tools ({len(self.available_tools)}):")
                for tool in self.available_tools:
                    print(f"  • {tool.name}: {tool.description}")
                
                # Run interactive loop
                await self.interactive_loop()
    
    async def call_tool(self, tool_name: str, arguments: dict) -> str:
        """Call a tool on the MCP server"""
        result = await self.session.call_tool(tool_name, arguments)
        return result.content[0].text
    
    def detect_tool_from_query(self, query: str) -> Optional[tuple[str, dict]]:
        """Detect which tool to use based on query keywords"""
        query_lower = query.lower()
        
        # Calculator - look for math operations
        math_pattern = r'(\d+\.?\d*)\s*([+\-*/])\s*(\d+\.?\d*)'
        if re.search(math_pattern, query) or any(word in query_lower for word in ['calculate', 'compute', 'what is']):
            match = re.search(math_pattern, query)
            if match:
                expr = f"{match.group(1)}{match.group(2)}{match.group(3)}"
                return ("calculator", {"expression": expr})
        
        # Current time
        if any(word in query_lower for word in ['time', 'date', 'today', 'now', 'when']):
            return ("get_time", {})
        
        # List files
        if any(word in query_lower for word in ['list', 'show']) and any(word in query_lower for word in ['file', 'director']):
            return ("list_files", {"path": "."})
        
        # System info
        if any(word in query_lower for word in ['system', 'computer', 'machine', 'platform', 'os']):
            return ("system_info", {})
        
        # Read file
        if 'read' in query_lower and 'file' in query_lower:
            # Try to extract filename
            match = re.search(r'read.*?file\s+(\S+)', query_lower)
            if match:
                return ("read_file", {"path": match.group(1)})
        
        return None
    
    async def process_query(self, query: str) -> str:
        """Process a user query with tools or LLM"""
        
        # First, try to detect if we should use a tool
        tool_call = self.detect_tool_from_query(query)
        
        if tool_call:
            tool_name, arguments = tool_call
            print(f"[Using tool: {tool_name}]", end="", flush=True)
            
            try:
                tool_result = await self.call_tool(tool_name, arguments)
                print(f" → Result: {tool_result}")
                
                # Return result directly for speed (CPU inference is slow)
                # You can enable LLM formatting by uncommenting below:
                # print("[Formatting with LLM...]", end="", flush=True)
                # prompt = f"User asked: {query}\nTool returned: {tool_result}\nProvide a natural response."
                # response = self.llm.generate(prompt, max_length=150)
                # print(" Done!")
                # return response
                
                return tool_result
            
            except Exception as e:
                return f"Error using tool: {str(e)}"
        
        # If no tool detected, use LLM directly
        print("[Generating with LLM...]", end="", flush=True)
        response = self.llm.generate(query, max_length=256)
        print(" Done!")
        return response
    
    async def interactive_loop(self):
        """Run interactive chat loop"""
        print("\n" + "="*60)
        print("MCP Client with Qwen2.5 1.5B + Local Tools")
        print("="*60)
        print("\nExample queries:")
        print("  • What is 25 * 48?")
        print("  • What time is it?")
        print("  • List files in current directory")
        print("  • What system am I running on?")
        print("  • Read file README.md")
        print("\nNote: Tool calls are instant. LLM responses take 10-30s on CPU.")
        print("Type 'quit' to exit\n")
        
        while True:
            try:
                query = input("You: ").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("Goodbye!")
                    break
                
                if not query:
                    continue
                
                response = await self.process_query(query)
                print(f"\nAssistant: {response}\n")
            
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {str(e)}")


async def main():
    client = MCPClient()
    await client.connect_and_run()


if __name__ == "__main__":
    asyncio.run(main())
