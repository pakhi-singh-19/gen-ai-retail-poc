from app.config import embeddings_config
# from langchain_core.vectorstores import InMemoryVectorStore
# from langchain.vectorstores import Chroma
from langchain_chroma import Chroma

class Vector:
    def __init__(self):
        self.embeddings_config = embeddings_config
        self.index = None  # Initialize your vector store index here

    def process_documents(self, split_docs):
        # Generate embeddings for the documents and store them in the vector store
        if self.index is None:
            self.index = Chroma.from_documents(
                split_docs, 
                self.embeddings_config, 
                collection_name='policies',
                persist_directory='./chroma_db' #Saving to disk
            )
        else:
            self.index.add_documents(split_docs)
        

    def query(self, text: str, top_k: int = 5):
        # Query the vector store for similar documents
        db = Chroma(
                collection_name='policies',
                embedding_function=self.embeddings_config,
                persist_directory='./chroma_db' #Saving to disk
            )
        return db.similarity_search(text)
        # retriever option is also there in Chroma / FAISS