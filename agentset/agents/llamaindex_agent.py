"""
LlamaIndex Runner
-----------------
Supports 3 modes:
  - rag    → Index documents, answer questions using retrieved context
  - agent  → ReAct agent with tools (web search, calculator)
  - chat   → Conversational engine over indexed documents
"""

from schemas.models import LlamaIndexRequest, AgentResponse, LlamaIndexMode
from agents.llm_factory import get_llamaindex_llm


def run_llamaindex_agent(request: LlamaIndexRequest) -> AgentResponse:
    try:
        from llama_index.core import Settings, VectorStoreIndex, Document
        from llama_index.embeddings.huggingface import HuggingFaceEmbedding

        llm = get_llamaindex_llm(request.llm_provider, request.api_key)

        # Use free HuggingFace embeddings (no API key needed)
        embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

        Settings.llm = llm
        Settings.embed_model = embed_model

        if request.mode == LlamaIndexMode.rag:
            return _run_rag(request, llm)

        elif request.mode == LlamaIndexMode.agent:
            return _run_agent(request, llm)

        elif request.mode == LlamaIndexMode.chat:
            return _run_chat(request, llm)

        else:
            return AgentResponse(
                success=False,
                framework="llamaindex",
                output=None,
                error=f"Unknown mode: {request.mode}",
            )

    except Exception as e:
        return AgentResponse(
            success=False,
            framework="llamaindex",
            output=None,
            error=str(e),
        )


def _run_rag(request: LlamaIndexRequest, llm) -> AgentResponse:
    """RAG: Index provided documents and answer the query."""
    from llama_index.core import VectorStoreIndex, Document

    if not request.documents:
        return AgentResponse(
            success=False,
            framework="llamaindex",
            output=None,
            error="RAG mode requires at least one document in the 'documents' field.",
        )

    docs = [Document(text=doc) for doc in request.documents]
    index = VectorStoreIndex.from_documents(docs)

    query_engine = index.as_query_engine(similarity_top_k=request.similarity_top_k)
    response = query_engine.query(request.query)

    steps = []
    for node in response.source_nodes:
        steps.append(
            f"📄 Retrieved chunk (score: {node.score:.3f}): {node.text[:200]}..."
        )

    return AgentResponse(
        success=True,
        framework="llamaindex",
        output=str(response),
        steps=steps,
    )


def _run_agent(request: LlamaIndexRequest, llm) -> AgentResponse:
    """ReAct agent with tools — no documents needed."""
    from llama_index.core.agent import ReActAgent
    from llama_index.core.tools import FunctionTool
    from llama_index.tools.duckduckgo import DuckDuckGoSearchToolSpec

    # Web search tool (free, no key)
    search_spec = DuckDuckGoSearchToolSpec()
    search_tools = search_spec.to_tool_list()

    # Simple calculator tool
    def calculator(expression: str) -> str:
        """Evaluate a safe mathematical expression."""
        try:
            result = eval(expression, {"__builtins__": {}}, {})
            return str(result)
        except Exception as e:
            return f"Error: {e}"

    calc_tool = FunctionTool.from_defaults(fn=calculator, name="calculator")

    agent = ReActAgent.from_tools(
        search_tools + [calc_tool],
        llm=llm,
        verbose=True,
        max_iterations=8,
    )

    response = agent.query(request.query)

    return AgentResponse(
        success=True,
        framework="llamaindex",
        output=str(response),
        steps=[f"🤖 ReAct agent completed task: {request.query}"],
    )


def _run_chat(request: LlamaIndexRequest, llm) -> AgentResponse:
    """Conversational engine over indexed documents."""
    from llama_index.core import VectorStoreIndex, Document

    if not request.documents:
        return AgentResponse(
            success=False,
            framework="llamaindex",
            output=None,
            error="Chat mode requires documents to chat over.",
        )

    docs = [Document(text=doc) for doc in request.documents]
    index = VectorStoreIndex.from_documents(docs)

    chat_engine = index.as_chat_engine(
        chat_mode="condense_plus_context",
        similarity_top_k=request.similarity_top_k,
        verbose=True,
    )

    response = chat_engine.chat(request.query)

    return AgentResponse(
        success=True,
        framework="llamaindex",
        output=str(response),
        steps=[f"💬 Chat response generated from {len(request.documents)} document(s)"],
    )
