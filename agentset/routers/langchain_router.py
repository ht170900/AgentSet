from fastapi import APIRouter
from schemas.models import LangChainRequest, AgentResponse
from agents.langchain_agent import run_langchain_agent

router = APIRouter()


@router.post("/run", response_model=AgentResponse, summary="Run a LangChain ReAct Agent")
def run_langchain(request: LangChainRequest):
    """
    Runs a LangChain ReAct agent with selected tools.

    **Tools available:** web_search, wikipedia, calculator, python_repl

    **Free LLMs:** gemini (recommended), groq

    The agent will iteratively use tools to complete the task.
    """
    return run_langchain_agent(request)
