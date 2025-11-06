"""
Example MCP client for testing the Dash Robot MCP server.

This demonstrates how to connect to the server and call tools.
For production use, Claude Desktop will handle client connections automatically.
"""

from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client

# Create server parameters for stdio connection
server_params = StdioServerParameters(
    command="python",  # Executable
    args=["server.py"],  # Server script
    env=None,  # Optional environment variables
)


async def run():
    """Connect to the Dash Robot MCP server and test basic functionality."""
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            # List available tools
            tools = await session.list_tools()
            print("Available Tools:")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")

            # Example: Get available sounds
            print("\nGetting available sounds...")
            result = await session.call_tool("get_available_sounds", arguments={})
            print(f"Available sounds: {result.content[0].text}")

            # Example: Get sound descriptions
            print("\nGetting sound descriptions...")
            result = await session.call_tool("get_sound_descriptions", arguments={})
            print(f"Sound descriptions: {result.content[0].text}")

            # Example: Get movement limits
            print("\nGetting movement limits...")
            result = await session.call_tool("get_movement_limits", arguments={})
            print(f"Movement limits: {result.content[0].text}")

            # Note: To test actual robot commands, uncomment the following:
            # (Make sure your Dash robot is powered on and nearby)
            #
            # print("\nConnecting to Dash...")
            # result = await session.call_tool("connect_to_dash", arguments={})
            # print(f"Connection result: {result.content[0].text}")
            #
            # print("\nMaking Dash say 'hi'...")
            # result = await session.call_tool("dash_say", arguments={"sound_name": "hi"})
            # print(f"Say result: {result.content[0].text}")
            #
            # print("\nDisconnecting from Dash...")
            # result = await session.call_tool("disconnect_dash", arguments={})
            # print(f"Disconnect result: {result.content[0].text}")


if __name__ == "__main__":
    import asyncio

    asyncio.run(run())
