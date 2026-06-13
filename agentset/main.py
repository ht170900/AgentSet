from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import langchain_router, crewai_router, autogen_router, llamaindex_router
from routers import health_router, auth_router, context_router
from database import init_db

app = FastAPI(
    title="AgentSet API",
    description="Unified Agentic AI Platform — LangChain, CrewAI, AutoGen, LlamaIndex",
    version="1.0.0",
)

@app.on_event("startup")
def startup_event():
    init_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router.router, prefix="/health", tags=["Health"])
app.include_router(auth_router.router, prefix="/auth", tags=["Auth"])
app.include_router(context_router.router, prefix="/contexts", tags=["Contexts"])
app.include_router(langchain_router.router, prefix="/langchain", tags=["LangChain"])
app.include_router(crewai_router.router, prefix="/crewai", tags=["CrewAI"])
app.include_router(autogen_router.router, prefix="/autogen", tags=["AutoGen"])
app.include_router(llamaindex_router.router, prefix="/llamaindex", tags=["LlamaIndex"])


@app.get("/")
def root():
    return {
        "platform": "AgentSet",
        "version": "1.0.0",
        "frameworks": ["langchain", "crewai", "autogen", "llamaindex"],
        "docs": "/docs",
    }
