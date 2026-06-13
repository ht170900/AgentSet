from pydantic import BaseModel, Field
from typing import Optional, List, Any
from enum import Enum


class LLMProvider(str, Enum):
    gemini = "gemini"
    groq = "groq"
    openai = "openai"


# ─────────────────────────────────────────────
# LangChain Schemas
# ─────────────────────────────────────────────

class LangChainTool(str, Enum):
    web_search = "web_search"
    calculator = "calculator"
    wikipedia = "wikipedia"
    python_repl = "python_repl"


class LangChainRequest(BaseModel):
    task: str = Field(..., description="The task/question for the agent to solve")
    tools: List[LangChainTool] = Field(
        default=["web_search"],
        description="Tools the agent can use"
    )
    llm_provider: LLMProvider = Field(default=LLMProvider.gemini)
    api_key: str = Field(..., description="API key for the chosen LLM provider")
    max_iterations: int = Field(default=5, ge=1, le=15)

    class Config:
        json_schema_extra = {
            "example": {
                "task": "Research the latest trends in agentic AI and summarize them",
                "tools": ["web_search", "wikipedia"],
                "llm_provider": "gemini",
                "api_key": "your-gemini-api-key",
                "max_iterations": 5,
            }
        }


# ─────────────────────────────────────────────
# CrewAI Schemas
# ─────────────────────────────────────────────

class CrewAgent(BaseModel):
    role: str = Field(..., description="Agent role e.g. 'Researcher'")
    goal: str = Field(..., description="What this agent is trying to achieve")
    backstory: str = Field(..., description="Agent personality/context")
    tools: List[LangChainTool] = Field(default=[])


class CrewTask(BaseModel):
    description: str = Field(..., description="What this task involves")
    agent_role: str = Field(..., description="Which agent handles this task (must match an agent's role)")
    expected_output: str = Field(..., description="What a completed result looks like")


class CrewAIRequest(BaseModel):
    agents: List[CrewAgent] = Field(..., min_length=1, max_length=5)
    tasks: List[CrewTask] = Field(..., min_length=1)
    llm_provider: LLMProvider = Field(default=LLMProvider.gemini)
    api_key: str
    verbose: bool = Field(default=True)

    class Config:
        json_schema_extra = {
            "example": {
                "agents": [
                    {
                        "role": "Researcher",
                        "goal": "Find accurate information on any topic",
                        "backstory": "Expert researcher with deep internet search skills",
                        "tools": ["web_search"]
                    },
                    {
                        "role": "Writer",
                        "goal": "Write compelling, clear reports",
                        "backstory": "Senior content writer who turns research into readable articles",
                        "tools": []
                    }
                ],
                "tasks": [
                    {
                        "description": "Research the current state of quantum computing",
                        "agent_role": "Researcher",
                        "expected_output": "A list of key findings with sources"
                    },
                    {
                        "description": "Write a 3-paragraph article based on the research",
                        "agent_role": "Writer",
                        "expected_output": "A polished article ready to publish"
                    }
                ],
                "llm_provider": "gemini",
                "api_key": "your-gemini-api-key"
            }
        }


# ─────────────────────────────────────────────
# AutoGen Schemas
# ─────────────────────────────────────────────

class AutoGenAgent(BaseModel):
    name: str
    system_message: str = Field(..., description="Role prompt for this agent")
    is_human_proxy: bool = Field(
        default=False,
        description="If True, this agent acts as the human proxy (initiator)"
    )


class AutoGenRequest(BaseModel):
    agents: List[AutoGenAgent] = Field(..., min_length=2, max_length=6,
        description="At least 2 agents required. Exactly one should be human_proxy=True")
    initial_message: str = Field(..., description="The problem/task to kick off the conversation")
    max_turns: int = Field(default=5, ge=1, le=20)
    llm_provider: LLMProvider = Field(default=LLMProvider.gemini)
    api_key: str

    class Config:
        json_schema_extra = {
            "example": {
                "agents": [
                    {
                        "name": "ProductManager",
                        "system_message": "You are a product manager. Define requirements clearly.",
                        "is_human_proxy": True
                    },
                    {
                        "name": "Engineer",
                        "system_message": "You are a software engineer. Implement what the PM asks.",
                        "is_human_proxy": False
                    },
                    {
                        "name": "QA",
                        "system_message": "You are a QA engineer. Review and find issues.",
                        "is_human_proxy": False
                    }
                ],
                "initial_message": "Build a simple REST API for a todo app",
                "max_turns": 5,
                "llm_provider": "gemini",
                "api_key": "your-gemini-api-key"
            }
        }


# ─────────────────────────────────────────────
# LlamaIndex Schemas
# ─────────────────────────────────────────────

class LlamaIndexMode(str, Enum):
    rag = "rag"           # Query over uploaded documents
    agent = "agent"       # ReAct agent with tools
    chat = "chat"         # Conversational over documents


class LlamaIndexRequest(BaseModel):
    mode: LlamaIndexMode = Field(default=LlamaIndexMode.rag)
    query: str = Field(..., description="User's question or task")
    documents: Optional[List[str]] = Field(
        default=None,
        description="List of text documents to index and query over"
    )
    llm_provider: LLMProvider = Field(default=LLMProvider.gemini)
    api_key: str
    similarity_top_k: int = Field(default=3, ge=1, le=10)

    class Config:
        json_schema_extra = {
            "example": {
                "mode": "rag",
                "query": "What are the key findings from these documents?",
                "documents": [
                    "Quantum computing uses qubits instead of classical bits...",
                    "The latest breakthroughs in error correction show..."
                ],
                "llm_provider": "gemini",
                "api_key": "your-gemini-api-key",
                "similarity_top_k": 3
            }
        }


# ─────────────────────────────────────────────
# Shared Response Schema
# ─────────────────────────────────────────────

class AgentResponse(BaseModel):
    success: bool
    framework: str
    output: Any
    steps: Optional[List[str]] = None   # Intermediate steps/thoughts
    tokens_used: Optional[int] = None
    error: Optional[str] = None
