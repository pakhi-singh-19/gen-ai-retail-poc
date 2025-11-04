from langgraph.graph import StateGraph, END
from agents.faq_agent import FaqAgent
from agents.summarizer_agent import SummarizerAgent
from agents.order_agent import OrderAgent
from agents.fallback_agent import FallbackAgent
from agents.router_agent import RouterAgent
from app.state import State
from app.config import llm

class Orchestrator:
    def __init__(self, model):
        self.llm = model
        self.state_graph = StateGraph(State)
        self.graph = None

    def configure_workflow(self):
        faq_agent = FaqAgent(self.llm)
        order_agent = OrderAgent(self.llm)
        summarizer_agent = SummarizerAgent(self.llm)
        fallback_agent = FallbackAgent()
        router_agent = RouterAgent(self.llm)

        self.state_graph.add_node("router_agent", router_agent.route)
        self.state_graph.add_node("faq_agent", faq_agent.faq)
        self.state_graph.add_node("order_agent", order_agent.order)
        self.state_graph.add_node("fallback_agent", fallback_agent.handle)
        self.state_graph.add_node("summarizer_agent", summarizer_agent.summarize)

        self.state_graph.set_entry_point("router_agent")

        # Dynamic router edges: route based on detected intents
        def router_edge(state: State):
            """Return the list of next agent nodes based on router output."""
            categories = state.get("categories", [])

            # If router fails to classify → go to fallback node
            if not categories:
                return ["fallback_agent"]

            return categories
        
        # Add conditional edges from router to relevant agents
        self.state_graph.add_conditional_edges(
            "router_agent",
            router_edge,
            {
                "faq_agent": "faq_agent",
                "order_agent": "order_agent",
                "fallback_agent": "fallback_agent"
            }
        )

        # Agents → Summarizer
        self.state_graph.add_edge("faq_agent", "summarizer_agent")
        self.state_graph.add_edge("order_agent", "summarizer_agent")

        # Fallback → END
        self.state_graph.add_edge("fallback_agent", END)

        # Summarizer → END
        self.state_graph.add_edge("summarizer_agent", END)

        self.graph = self.state_graph.compile()

    async def handle_request(self, query: str) -> str:
        initial_state = State({'query': query})
        final_state = await self.graph.ainvoke(initial_state)
        response_list = final_state.get("response", [])
        
        if isinstance(response_list, list):
            response_str = " ".join(response_list)
        else:
            response_str = str(response_list)
           
        return {"response": response_str}
        
orchestrator = Orchestrator(llm)
orchestrator.configure_workflow()
graph = orchestrator.graph