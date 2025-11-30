# Local MCP System with Qwen2.5 1.5B

A complete Model Context Protocol (MCP) implementation featuring:
- **Local LLM**: Qwen2.5 1.5B for natural language processing
- **MCP Server**: Provides tools via MCP protocol (stdio transport)
- **MCP Client**: Connects LLM to tools seamlessly

## Architecture

```
┌─────────────┐      ┌─────────────┐      ┌──────────────┐
│   User      │─────▶│ MCP Client  │─────▶│  Qwen2.5 LLM │
│  (You)      │      │  (Python)   │      │   (Local)    │
└─────────────┘      └──────┬──────┘      └──────────────┘
                            │
                            │ MCP Protocol
                            │ (stdio)
                            ▼
                     ┌──────────────┐
                     │  MCP Server  │
                     │   (Python)   │
                     └──────┬───────┘
                            │
                ┌───────────┼───────────┬───────────┐
                ▼           ▼           ▼           ▼
           [Calculator] [Time]     [Files]   [System Info]
```

## Quick Start

### 1. Install uv (Python package manager)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
```

### 2. Install dependencies
```bash
uv pip install mcp torch transformers httpx
```

### 3. Test the MCP system (instant results)
```bash
python quick_test.py
```

### 4. Run the full system with LLM
```bash
python mcp_client.py
```

**Note:** First run downloads the Qwen2.5 1.5B model (~3GB). CPU inference takes 10-30 seconds per response.

## Usage Examples

### Quick Test (No LLM - Instant)
```bash
$ python quick_test.py

Testing MCP system (without LLM)...

✓ Connected! Found 5 tools

Test 1: What is 12 * 10?
Answer: 120

Test 2: What time is it?
Answer: 2025-11-27 14:58:25 Thursday

Test 3: List files
Answer: .gitignore, README.md, mcp_client.py...

✓ MCP system is working perfectly!
```

### Full System with LLM
```bash
$ python mcp_client.py

Loading Qwen2.5 1.5B model...
✓ Model loaded!

Connecting to MCP server...
✓ Connected! Available tools (5):
  • calculator: Evaluate mathematical expressions
  • get_time: Get the current date and time
  • list_files: List files in a directory
  • system_info: Get system information
  • read_file: Read contents of a text file

You: What is 25 * 48?
[Using tool: calculator] → Result: 1200
Assistant: 1200

You: What time is it?
[Using tool: get_time] → Result: 2025-11-27 15:30:45 Thursday
Assistant: 2025-11-27 15:30:45 Thursday

You: quit
Goodbye!
```

## Project Structure

```
.
├── mcp_server.py      # MCP server with 5 tools
├── mcp_client.py      # MCP client with LLM integration
├── llm_handler.py     # Qwen2.5 1.5B wrapper
├── quick_test.py      # Fast test without LLM
├── pyproject.toml     # Dependencies
└── README.md          # This file
```

## Available Tools

### 1. Calculator
Safely evaluates mathematical expressions.
```python
# Example: "What is 123 * 456?"
calculator(expression="123*456")
# Returns: "56088"
```

### 2. Get Time
Returns current date and time.
```python
# Example: "What time is it?"
get_time()
# Returns: "2025-11-27 15:30:45 Thursday"
```

### 3. List Files
Lists files in a directory.
```python
# Example: "Show me the files here"
list_files(path=".")
# Returns: "file1.py\nfile2.py\n..."
```

### 4. System Info
Returns system information.
```python
# Example: "What system am I on?"
system_info()
# Returns: {"os": "Darwin", "architecture": "arm64", ...}
```

### 5. Read File
Reads contents of a text file.
```python
# Example: "Read file README.md"
read_file(path="README.md")
# Returns: file contents (truncated at 1000 chars)
```

## How It Works

1. **User Query** → Client receives your question
2. **Tool Detection** → Client analyzes if a tool is needed (keyword matching)
3. **MCP Call** → If yes, calls appropriate tool via MCP protocol (stdio)
4. **Response** → Tool result returned instantly (or LLM formats it)

## Technical Details

### MCP Protocol
- **Transport**: stdio (standard input/output)
- **Client**: `mcp.client.stdio.stdio_client`
- **Server**: `mcp.server.stdio.stdio_server`
- **Session**: Async context managers for proper lifecycle

### LLM
- **Model**: Qwen/Qwen2.5-1.5B-Instruct
- **Device**: Auto-detected (CUDA if available, else CPU)
- **Inference**: ~10-30 seconds per response on CPU

### Dependencies
- `mcp>=1.0.0` - Model Context Protocol SDK
- `torch>=2.0.0` - PyTorch for LLM
- `transformers>=4.35.0` - Hugging Face transformers
- `httpx>=0.25.0` - HTTP client (MCP dependency)

## Performance

| Operation | Time |
|-----------|------|
| MCP server startup | <1s |
| MCP client connection | <1s |
| Tool execution | <0.1s |
| LLM model loading | ~30s (first time) |
| LLM inference (CPU) | 10-30s per response |
| LLM inference (GPU) | 1-3s per response |

## Troubleshooting

### Model loading is slow
- **First run**: Downloads ~3GB model (one-time)
- **CPU mode**: Inference is slow but works
- **Solution**: Use GPU if available, or be patient

### MCP connection hangs
- **Check**: Ensure `mcp` package is installed
- **Test**: Run `python quick_test.py` to verify MCP works
- **Fix**: Reinstall with `uv pip install mcp`

### Out of memory
- **Cause**: Model requires ~4GB RAM
- **Solution**: Close other applications or use a machine with more RAM

### Import errors
```bash
# Reinstall dependencies
uv pip install mcp torch transformers httpx
```

## Development

### Adding New Tools

1. **Add tool definition** in `mcp_server.py`:
```python
@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        # ... existing tools ...
        types.Tool(
            name="my_tool",
            description="What my tool does",
            inputSchema={
                "type": "object",
                "properties": {
                    "param": {"type": "string"}
                },
                "required": ["param"]
            }
        )
    ]
```

2. **Implement tool handler** in `mcp_server.py`:
```python
@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None) -> list[types.TextContent]:
    if name == "my_tool":
        param = arguments.get("param", "")
        result = do_something(param)
        return [types.TextContent(type="text", text=result)]
```

3. **Add detection logic** in `mcp_client.py`:
```python
def detect_tool_from_query(self, query: str) -> Optional[tuple[str, dict]]:
    if 'keyword' in query.lower():
        return ("my_tool", {"param": "value"})
```

### Testing

```bash
# Test MCP protocol only (fast)
python quick_test.py

# Test full system with LLM (slow)
python mcp_client.py
```

## Requirements

- **Python**: 3.10+
- **RAM**: 4GB minimum (8GB recommended)
- **Disk**: 3GB for model
- **OS**: macOS, Linux, or Windows

## License

MIT

## Credits

- **MCP SDK**: Anthropic's Model Context Protocol
- **LLM**: Qwen2.5 by Alibaba Cloud
- **Package Manager**: uv by Astral


### New MCP SERVER using FASTMCP
mcp_server_fastmcp.py - New file which sets up the MCP server on HTTPS endpoint using transport IO. 
#### Instructions to run server locally
- uvicorn mcp_server_fastmcp:app --host 0.0.0.0 --port 8000
- Expose server via ngrok
    - ngrok http 8000
    - This will provide the URL on which the MCP server is available e.g. https://<random>.ngrok-free.app
- Use this server in google colab to connect to the local tools