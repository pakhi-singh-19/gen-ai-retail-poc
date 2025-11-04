import os
from dotenv import load_dotenv
from google.cloud import aiplatform
from langchain_google_vertexai import VertexAI, ChatVertexAI, VertexAIEmbeddings

# Load .env file
load_dotenv()

class Settings:
    GOOGLE_APPLICATION_CREDENTIALS: str = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    GOOGLE_CLOUD_PROJECT: str = os.getenv("GOOGLE_CLOUD_PROJECT")
    VERTEX_AI_LOCATION: str = os.getenv("VERTEX_AI_LOCATION", "us-central1")
    # PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY")
    # PINECONE_ENV: str = os.getenv("PINECONE_ENV")
    # PINECONE_POLICY_INDEX: str = os.getenv("PINECONE_POLICY_INDEX")

    aiplatform.init(project=GOOGLE_CLOUD_PROJECT, location=VERTEX_AI_LOCATION)


llm = VertexAI(model="gemini-2.5-flash", temperature=0.2)
chat_model = ChatVertexAI(model="gemini-2.5-flash", temperature=0.2)
embeddings_config = VertexAIEmbeddings(model_name="gemini-embedding-001")