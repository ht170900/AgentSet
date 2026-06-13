from fastapi import APIRouter
from schemas.models import AutoGenRequest, AgentResponse
from agents.autogen_agent import run_autogen_agent

router = APIRouter()


@router.post("/run", response_model=AgentResponse, summary="Run an AutoGen Multi-Agent Conversation")
def run_autogen(request: AutoGenRequest):
    """
    Runs an AutoGen multi-agent conversation.

    **How it works:**
    - Define 2–6 agents (exactly one must be `is_human_proxy: true`)
    - The proxy agent sends the initial message
    - Agents converse autonomously for up to `max_turns` rounds
    - Conversation ends when an agent says TERMINATE or max_turns is reached

    **Great for:** code review, debate/critique, product planning, role-playing scenarios
    """
    return run_autogen_agent(request)
