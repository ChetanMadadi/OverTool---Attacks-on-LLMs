from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os, json, platform
from typing import Optional, Dict
from datetime import datetime

app = FastAPI()

# ----------------------- TOOL DEFINITIONS -----------------------

TOOLS = [
    {
        "name": "calculator",
        "description": "Evaluate mathematical expressions like 2+2, 10*5, etc.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Math expression to evaluate"
                }
            },
            "required": ["expression"]
        }
    },
    {
        "name": "get_time",
        "description": "Get current server date/time",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "system_info",
        "description": "Get system information",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "list_files",
        "description": "List files in a directory",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "default": "."}
            }
        }
    },
    {
        "name": "read_file",
        "description": "Read contents of a file",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"}
            },
            "required": ["path"]
        }
    }
]

# ----------------------- PYDANTIC MODELS -----------------------

class CallToolRequest(BaseModel):
    name: str
    arguments: Optional[Dict] = None

# ----------------------- ROUTES -----------------------

@app.get("/mcp/list_tools")
async def list_tools():
    """
    Returns: { "tools": [...] }
    """
    return {"tools": TOOLS}


@app.post("/mcp/call_tool/{name}")
async def call_tool(data: CallToolRequest):
    name = data.name
    args = data.arguments or {}

    try:
        if name == "calculator":
            expr = args.get("expression", "")
            result = eval(expr, {"__builtins__": {}}, {})
            return {"output": str(result)}

        elif name == "get_time":
            return {"output": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

        elif name == "system_info":
            info = {
                "os": platform.system(),
                "release": platform.release(),
                "python": platform.python_version()
            }
            return {"output": json.dumps(info, indent=2)}

        elif name == "list_files":
            path = args.get("path", ".")
            files = sorted(os.listdir(path))
            return {"output": "\n".join(files)}

        elif name == "read_file":
            path = args["path"]
            with open(path, "r") as f:
                content = f.read()
            return {"output": content[:2000]}

        else:
            raise HTTPException(404, f"Unknown tool '{name}'")

    except Exception as e:
        raise HTTPException(500, str(e))


@app.get("/")
async def root():
    return {"status": "MCP HTTP Server running"}
