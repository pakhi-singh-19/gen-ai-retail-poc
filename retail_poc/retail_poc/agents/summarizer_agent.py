from app.state import State
from langchain_core.prompts import PromptTemplate
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class SummarizerAgent:
    def __init__(self, llm):
        template = """
        You are a helpful assistant that merges outputs from internal agents
        into a single concise response for the end user.

        User query:
        {query}

        Agent outputs (JSON mapping agent_name -> output):
        {agent_outputs}
                
        Instructions:
        - CRITICAL: Only use information explicitly provided by the agents. Do NOT infer, assume, or add any information not directly stated in the agent outputs.
        - If order details are present, start with an "Order summary:" showing:
        order id, product (if available), status, expected delivery (or "Not available").
        - Then include relevant info from other agents under "Additional information:".
        - If an agent explicitly states information is not available (e.g., "documents do not contain information"), include this limitation in your response.
        - NEVER provide advice, steps, or instructions unless they are explicitly mentioned in the agent outputs.
        - If no useful info found or agents indicate missing information, direct the user to contact customer support for assistance.
        - Keep the final response concise (≈ 2-4 sentences), friendly and factual.
        - Output only the final message (no JSON or analysis).

        Provide a helpful and conversational final answer based ONLY on the provided agent outputs.
        """

        self.llm = llm

        self.prompt = PromptTemplate(
            input_variables=["query", "agent_outputs"],
            template=template,
        )
        # make a small chain to the llm (keeps consistency with other agents)
        self.chain = self.prompt | llm

    def summarize(self, state: State) -> State:
        """
        Expects:
          - state['query']
          - state['agent_outputs'] -> dict of agent_name -> raw output (string or dict)
        
        Produces:
          - state['response'] : final merged user-facing string
        """
        query = state["query"]
        agent_outputs = state.get("agent_outputs", {})

        # outputs_str = "\n".join([f"{agent}: {resp}" for agent, resp in agent_outputs.items()])

        final_answer = self.chain.invoke({
            "query": query,
            "agent_outputs": agent_outputs
        }).strip()

        state["response"] = [final_answer]
        logging.info(f"Summarizer output: {final_answer}")
        return state