from fastapi import APIRouter
from schemas.models import LlamaIndexRequest, AgentResponse
from agents.llamaindex_agent import run_llamaindex_agent

router = APIRouter()


@router.post("/run", response_model=AgentResponse, summary="Run a LlamaIndex RAG or Agent")
def run_llamaindex(request: LlamaIndexRequest):
    """
    Runs a LlamaIndex pipeline in one of 3 modes:

    - **rag** → Index your documents and answer a query using retrieved context
    - **agent** → ReAct agent with web search and calculator (no docs needed)
    - **chat** → Conversational engine that chats over your documents

    **Great for:** document Q&A, knowledge base chat, research assistants

    **Embeddings:** Free HuggingFace embeddings used (no extra API key needed)
    """
    return run_llamaindex_agent(request)
