from langchain.memory import ConversationBufferMemory

class WorkingMemory:
    """
    A lightweight working memory to store chat history per session.
    """
    def __init__(self):
        # You can extend this to Redis or a DB later
        self.sessions = {}

    def get_session_memory(self, session_id: str):
        if session_id not in self.sessions:
            self.sessions[session_id] = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True
            )
        return self.sessions[session_id]

    def clear_session(self, session_id: str):
        if session_id in self.sessions:
            del self.sessions[session_id]
