from fastapi import APIRouter
from schemas.models import CrewAIRequest, AgentResponse
from agents.crewai_agent import run_crewai_agent

router = APIRouter()


@router.post("/run", response_model=AgentResponse, summary="Run a CrewAI Multi-Agent System")
def run_crewai(request: CrewAIRequest):
    """
    Runs a multi-agent CrewAI system with custom agents and tasks.

    **How it works:**
    - Define 1–5 agents, each with a role, goal, and backstory
    - Define tasks and assign each to an agent by role
    - Agents collaborate sequentially to complete all tasks

    **Great for:** research + writing pipelines, analysis workflows, multi-step automation
    """
    return run_crewai_agent(request)
