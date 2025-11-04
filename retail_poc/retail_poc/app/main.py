from fastapi import FastAPI
from docs.document_processor import DocumentProcessor
from vector.vector import Vector
from app.orchestrator import orchestrator
from app.state import AskResponse

app = FastAPI()
vector = Vector()

@app.get("/ask")
async def ask(query: str):
    response = await orchestrator.handle_request(query)
    return response
    
@app.get("/ingest-policy")
def ingest_policy(filename: str):
    doc = DocumentProcessor(filename)
    split_docs = doc.load_documents()
    vector.process_documents(split_docs)
    return {"message": "Policy ingested successfully"}

@app.get("/query-policy")
def query_policy(query: str):
    results = vector.query(query, top_k=5)
    return {"results": [str(result) for result in results]}