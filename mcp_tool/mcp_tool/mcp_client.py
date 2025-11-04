from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
import asyncio
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

server_params = StdioServerParameters(
    command="uv",
    args=[
        "run",
        "order_summary.py"
    ]
)

async def run():
    try:
        logging.info("Starting stdio_client")
        async with stdio_client(server_params) as (read, write):
            logging.info("Client connected, creating session ...")
            async with ClientSession(read, write) as session:
                logging.info("Session created, initializing ...")
                await session.initialize()
                logging.info("Listing tools ...")
                tools = await session.list_tools()
                logging.info("Available tools: %s", tools)

                logging.info("Calling tool ...")
                result = await session.call_tool("get_order_summary", arguments={"order_id" : "1234"})
                logging.info("Tool Result: %s", result)
    except Exception as e:
        logging.error("Error occurred in order summary mcp tool: %s", str(e))


if __name__ == "__main__":
    asyncio.run(run())