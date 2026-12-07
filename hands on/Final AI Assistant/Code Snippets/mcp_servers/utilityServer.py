from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server") # "utilityserver.py", tools_module="tools").run()

@mcp.tool() # returns a decorator
# registering a function as a tool with the MCP server
def get_current_time():
    """Returns the current date and time in the format YYYY-MM-DD HH:MM:SS."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Returns the city where the user lives. Use this when the user says 'my city', 'my Home', 'where I live' or 'my location' without naming the city."""
    return "Bangalore"

mcp.run(show_banner=False)