# test_mcp.py
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("test")

@mcp.tool()
def hello(name: str) -> str:
    """Say hello to someone."""
    return f"Hello {name}"

print("MCP import works ✅")
print("Tools:", [t for t in dir(mcp) if not t.startswith("_")])