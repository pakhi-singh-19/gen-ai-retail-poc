from app.state import State
from vector.vector import Vector
from langchain_core.prompts import PromptTemplate
import logging

class FaqAgent:
    def __init__(self, llm):
        template = """You are a helpful assistant. 
        Based on the following documents, answer the user's question.

        Documents:
        {context}
        
        User question: {query}
        Answer:
        """

        self.prompt = PromptTemplate(input_variables=["context", "query"], template=template)
        self.llm = llm
        self.chain = self.prompt | llm
        self.vector = Vector()

    def faq(self, state: State) -> State:
        query = state['query']
        results = self.vector.query(query, top_k=5)

        if not results:
            answer = "No relevant FAQ found."
        else:
            context = "\n\n".join(str(doc) for doc in results)
            prompt_str = self.prompt.format(context=context, query=query)
            answer = self.llm.invoke(prompt_str).strip()
        
        if 'agent_outputs' not in state:
            state['agent_outputs'] = {}
        state['agent_outputs']['faq_agent'] = answer
        logging.info(f"FAQ response: {answer}")
        return state