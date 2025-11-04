from typing import Optional, Dict, Any, List
from typing_extensions import TypedDict, Annotated
from pydantic import BaseModel
import operator

class AskResponse(BaseModel):
    response: str

def keep_non_empty(a, b):
    return a if a else b

def append_responses(a: List[str], b: List[str]) -> List[str]:
    return (a or []) + (b or [])

class State(TypedDict, total=False):
    """
    Shared conversation state flowing across agents.
    """
    # Input
    query: Annotated[str, keep_non_empty]
    
    # Classification categories (if any)
    categories: Annotated[List[str], operator.add]

    # Final response for user (summarized / selected from agents)
    response: Annotated[List[str], append_responses]

    # Raw outputs from individual agents
    agent_outputs: Annotated[Dict[str, Any], operator.or_]