#!/usr/bin/env python3
"""MCP Server with common tools"""

import json
import os
import platform
from datetime import datetime
from pathlib import Path

from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
import mcp.server.stdio


# Create server instance
server = Server("local-tools-server")


@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """List available tools"""
    return [
        types.Tool(
            name="calculator",
            description="Evaluate mathematical expressions like 2+2, 10*5, etc.",
            inputSchema={
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Mathematical expression to evaluate"
                    }
                },
                "required": ["expression"]
            }
        ),
        types.Tool(
            name="get_time",
            description="Get the current date and time",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        types.Tool(
            name="list_files",
            description="List files in a directory",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Directory path (default: current directory)",
                        "default": "."
                    }
                }
            }
        ),
        types.Tool(
            name="system_info",
            description="Get system information (OS, architecture, Python version)",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        types.Tool(
            name="read_file",
            description="Read contents of a text file",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the file to read"
                    }
                },
                "required": ["path"]
            }
        )
    ]


@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent]:
    """Handle tool execution"""
    
    if arguments is None:
        arguments = {}
    
    try:
        if name == "calculator":
            expr = arguments.get("expression", "")
            # Safe eval with limited scope
            result = eval(expr, {"__builtins__": {}}, {
                "abs": abs, "round": round, "min": min, "max": max,
                "sum": sum, "pow": pow
            })
            return [types.TextContent(type="text", text=str(result))]
        
        elif name == "get_time":
            now = datetime.now()
            time_str = now.strftime("%Y-%m-%d %H:%M:%S %A")
            return [types.TextContent(type="text", text=time_str)]
        
        elif name == "list_files":
            path = arguments.get("path", ".")
            files = os.listdir(path)
            result = "\n".join(sorted(files))
            return [types.TextContent(type="text", text=result)]
        
        elif name == "system_info":
            info = {
                "operating_system": platform.system(),
                "release": platform.release(),
                "architecture": platform.machine(),
                "processor": platform.processor(),
                "python_version": platform.python_version()
            }
            return [types.TextContent(type="text", text=json.dumps(info, indent=2))]
        
        elif name == "read_file":
            path = arguments.get("path", "")
            with open(path, 'r') as f:
                content = f.read()
            # Limit content length
            if len(content) > 1000:
                content = content[:1000] + "\n... (truncated)"
            return [types.TextContent(type="text", text=content)]
        
        else:
            return [types.TextContent(type="text", text=f"Unknown tool: {name}")]
    
    except Exception as e:
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]


async def main():
    """Run the MCP server using stdio transport"""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="local-tools-server",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
