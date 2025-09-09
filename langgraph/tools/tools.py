from langchain_mcp_adapters.client import MultiServerMCPClient
from core.config_manager import ConfigManager 

config_manager = ConfigManager()

MCP_SERVER_URL = config_manager.get("MCP_SERVER_URL") # e.g., "gr-XXXXXXXXXXXX"
TRANSPORT = config_manager.get("TRANSPORT") # e.g., "1" or "$LATEST"

async def get_mcp_tool():
    client = MultiServerMCPClient(
        {
            "fastmcp": {
                # make sure you start your weather server on port 8000
                "url": MCP_SERVER_URL,
                "transport":TRANSPORT,
            }
        }
    )
    tools = await client.get_tools()
    return tools