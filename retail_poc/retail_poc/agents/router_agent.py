from app.state import State
from langchain_core.prompts import PromptTemplate
import logging
import json
import re

class RouterAgent:
    def __init__(self, llm):
        template = """
            You are a router for a retail assistant.
            Analyze the user query and provide confidence scores (0 - 100) for each of the following categories:
            1. faq - queries about company policies like cancellation, return, refund, exchange, etc.\n
            2. order - queries about order details\n
            3. product - queries about recommendations, features, availability\n
            
            Return your response *strictly* in the following JSON format:\n
            {{
              "intent": [
                    {{"category": "product", "score": 85}},
                    {{"category": "order", "score": 60}},
                    {{"category": "faq", "score": 96}}
                  ]
            }}
            
            Use the following examples as guidance:\n
            - What is the exchange policy? → product: 20, order: 5, faq: 95\n
            - What is the refund policy for my order 1234? → product: 20, order: 95, faq: 90\n
            - Recommend blue nike women's shoes in size 6 → product: 95, order: 5, faq: 10\n
            - How do I track my shipment? → product: 10, order: 85, faq: 80\n\n
            
                       
            Query: {query}\n\n
            Return only valid JSON — no extra text or explanation.
        """

        self.prompt = PromptTemplate(input_variables=["query"], template=template)
        self.llm = llm
        self.chain = self.prompt | llm

    def _extract_json_from_response(self, raw_result: str) -> str:
        """Extract JSON from LLM response, handling markdown code blocks."""
        # CHANGE: Strip whitespace first
        cleaned = raw_result.strip()
        
        # CHANGE: Check if response is wrapped in markdown code blocks
        if cleaned.startswith('```'):
            # CHANGE: Use regex to extract content between code blocks
            json_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', cleaned, re.DOTALL)
            if json_match:
                return json_match.group(1).strip()
        
        # CHANGE: Return original if no markdown formatting found
        return cleaned

    def route(self, state: State) -> State:
        try:
            raw_result = self.chain.invoke({"query": state['query']}).strip()
            logging.info(f"[RouterAgent] Raw LLM Output: {raw_result}")

            # CHANGE: Extract JSON from potentially markdown-wrapped response
            json_content = self._extract_json_from_response(raw_result)
            logging.info(f"[RouterAgent] Extracted JSON: {json_content}")

            # Parse JSON response
            try:
                result_json = json.loads(json_content)
                intent_data = result_json.get("intent", [])
            except json.JSONDecodeError as e:
                logging.error(f"[RouterAgent] JSON parsing failed: {json_content}, Error: {e}")
                intent_data = []

            # Filter categories with score > 80 and map to agents 
            high_confidence_categories = [] 
            mapped_agents = []

            for item in intent_data:
                category = item.get("category", "").lower()
                score = item.get("score", 0)

                if score >= 80:
                    high_confidence_categories.append(category)

                    # Map categories to agent names 
                    if category == "order": 
                        mapped_agents.append("order_agent")
                    elif category == "faq": 
                        mapped_agents.append("faq_agent")

            state["categories"] = mapped_agents

            logging.info(f"[RouterAgent] Intent data: {intent_data}")
            logging.info(f"[RouterAgent] High confidence: {high_confidence_categories}")
            logging.info(f"[RouterAgent] Routing to: {mapped_agents}")

        except Exception as e:
            logging.error(f"[RouterAgent] Error in routing: {e}")
            state["categories"] = ["fallback_agent"]            
        
        return state