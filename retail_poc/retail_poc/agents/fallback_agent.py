from app.state import State

class FallbackAgent:
    def __init__(self):
        pass

    def handle(self, state: State) -> State:
        answer = "Sorry, I couldn’t understand your request. Can you please rephrase?"

        # Store in agent_outputs
        # state.setdefault("agent_outputs", {})["fallback_agent"] = answer
        state["response"] = [answer]
        return state