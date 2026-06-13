from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def health_check():
    return {
        "status": "ok",
        "platform": "AgentSet",
        "frameworks": {
            "langchain": "ready",
            "crewai": "ready",
            "autogen": "ready",
            "llamaindex": "ready",
        },
        "llm_providers": ["gemini (free)", "groq (free)", "openai"],
    }
