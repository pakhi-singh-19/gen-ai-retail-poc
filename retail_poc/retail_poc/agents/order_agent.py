from app.state import State
from agents.mcp_client import MCPClient 
from langchain_core.messages import AIMessage, ToolMessage
from mcp import StdioServerParameters 
import logging 
import json 

default_server_params = StdioServerParameters( 
    command="uv", 
    args=[ "run", 
    # "C:\\Users\\pakhi\\OneDrive\\Desktop\\mcp_tool\\order_summary.py", 
    "C:\\Users\\paksingh\\OneDrive - Publicis Groupe\\Desktop\\gen-ai\\mcp_tool\\mcp_tool\\order_summary.py" ] ) 
    
def extract_final_message(agent_response) -> str: 
    """Extract the last natural language message from the LLM agent response.""" 
    messages = agent_response.get("messages", []) 
    for msg in reversed(messages): 
        if isinstance(msg, AIMessage) and msg.content: 
            return msg.content 
        return "No valid response found." 
        
def extract_tool_json(agent_response) -> dict: 
    """Extract structured JSON payload from ToolMessage (if present).""" 
    messages = agent_response.get("messages", []) 
    for msg in messages: 
        if isinstance(msg, ToolMessage): 
            try: 
                return json.loads(msg.content) 
            except Exception: 
                logging.warning(f"Could not parse tool message content: {msg.content}") 
                return {"raw_tool_output": msg.content} 
            return {} 
            
class OrderAgent: 
    def __init__(self, llm, mcp_client=None): 
        self.llm = llm 
        self.mcp_client = mcp_client or MCPClient(default_server_params) 
        
    async def order(self, state: State) -> State: 
        query = state.get("query", "") 
        logging.info(f"OrderAgent received query: {query}") 
        try: 
            prompt = f""" 
            Role : You are an order assistant for an E-Commerce application. 
            Task: You have to answer all user queries related to their orders.
            In order to achieve this, you have to first extract the order_id from 
            the user query. Then, use the order_id for answering user queries. 
            
            Input : User query : {query} 
            """ 
            logging.info(f"OrderAgent modified query: {prompt}") 
            
            # Delegate to MCPClient agent (LLM + tool), 
            # let LLM decide whether to call tool or not 
            logging.info("Attempting to connect to MCPClient...") 
            
            llm_response = await self.mcp_client.run_with_agent(prompt) 
            
            logging.info("Successfully received response from MCPClient.") 
            
            # Extract final message + structured JSON 
            final_answer = extract_final_message(llm_response) 
            structured_data = extract_tool_json(llm_response) 
            
            if 'agent_outputs' not in state: 
                state['agent_outputs'] = {} 
            
            state['agent_outputs']['order_agent'] = { 
                "message": final_answer, 
                "data": structured_data, 
            } 
            
        except Exception as e: 
            logging.error(f"OrderAgent error: {e}") 
            state["response"] = "Sorry, I couldn't process your order query." 
            
        return state