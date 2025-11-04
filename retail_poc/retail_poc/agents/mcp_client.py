import asyncio
import logging
import traceback

from langchain_mcp_adapters.tools import load_mcp_tools
from langchain.agents import initialize_agent, AgentType
from langchain_google_vertexai import VertexAI
from langgraph.prebuilt import create_react_agent
from mcp import ClientSession
from mcp.client.stdio import stdio_client
from app.config import chat_model

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class MCPClient:
    def __init__(self, server_params):
        self.server_params = server_params

    async def run_with_agent(self, query: str):
        """
        Passes the query to an LLM + MCP tool agent.
        The LLM decides whether to use the tool or answer directly.
        """
        try:
            logging.info("Starting MCP client session...")
            async with stdio_client(self.server_params) as (read, write):
                logging.info("Connected to MCP server.")
                async with ClientSession(read, write) as session:
                    logging.info("Initializing session...")
                    await session.initialize()
                    logging.info("Session initialized.")

                    # Load MCP tools into LangChain
                    logging.info("Loading MCP tools...")
                    tools = await load_mcp_tools(session)
                    logging.info(f"MCP tools loaded. {tools}")

                    # Create a ReAct agent (LLM + tools)
                    agent = create_react_agent(model=chat_model, tools=tools)
                    logging.info("ReAct agent created.")
                    try:
                        logging.info(f"Invoking agent with query: {query}")
                        result = await agent.ainvoke({"messages": query})
                    except Exception as task_exception:
                        logging.error(f"Agent execution error: {task_exception}")
                        logging.error(traceback.format_exc())
                        return {"error": str(task_exception)}  
                    
                    logging.info(f"Agent output: {result}")
                    return result
        except Exception as e:
            logging.error(f"Error in MCPClient agent: {e}")
            logging.error(traceback.format_exc())
            return {"error": str(e)}