# 🤖 AgentForge — Unified Agentic AI Platform

> One API. Four frameworks. Infinite agents.

AgentForge is an open-source backend that unifies **LangChain**, **CrewAI**, **AutoGen**, and **LlamaIndex** behind a single FastAPI interface. Build, run, and showcase agentic AI systems — completely free.

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

---

## 🧠 What It Does

| Framework | Best For | Mode |
|-----------|----------|------|
| **LangChain** | Single ReAct agents with tools (search, calculator, Python) | Tool-use agent |
| **CrewAI** | Multi-agent teams (Researcher → Writer → Editor) | Sequential pipeline |
| **AutoGen** | Multi-agent conversations (PM ↔ Engineer ↔ QA) | Group chat |
| **LlamaIndex** | Document Q&A, RAG, knowledge base chat | RAG / Chat |

---

## 🆓 Free Stack

| Layer | Service | Cost |
|-------|---------|------|
| LLM | Google Gemini 1.5 Flash | Free (aistudio.google.com) |
| LLM | Groq (LLaMA 3) | Free (console.groq.com) |
| Embeddings | HuggingFace BGE | Free (no key needed) |
| Web Search | DuckDuckGo | Free (no key needed) |
| Hosting | Render Free Tier | Free |

---

## 🚀 Quick Start (Local)

```bash
# 1. Clone the repo
git clone https://github.com/yourusername/agentforge
cd agentforge

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env and add your Gemini or Groq API key

# 5. Run the server
uvicorn main:app --reload --port 8000

# 6. Open API docs
# http://localhost:8000/docs
```

---

## 📡 API Endpoints

```
GET  /              → Platform info
GET  /health        → Health check + framework status
POST /langchain/run → Run a LangChain ReAct agent
POST /crewai/run    → Run a CrewAI multi-agent crew
POST /autogen/run   → Run an AutoGen agent conversation
POST /llamaindex/run → Run a LlamaIndex RAG or agent
```

---

## 🔧 Example: CrewAI Research + Writing Crew

```bash
curl -X POST http://localhost:8000/crewai/run \
  -H "Content-Type: application/json" \
  -d '{
    "agents": [
      {
        "role": "Researcher",
        "goal": "Find accurate information on any topic",
        "backstory": "Expert researcher with deep web search skills",
        "tools": ["web_search"]
      },
      {
        "role": "Writer",
        "goal": "Write clear, engaging articles",
        "backstory": "Senior content writer who turns research into articles",
        "tools": []
      }
    ],
    "tasks": [
      {
        "description": "Research the current state of quantum computing in 2025",
        "agent_role": "Researcher",
        "expected_output": "A list of 5 key findings with sources"
      },
      {
        "description": "Write a 3-paragraph article based on the research findings",
        "agent_role": "Writer",
        "expected_output": "A polished article ready to publish"
      }
    ],
    "llm_provider": "gemini",
    "api_key": "YOUR_GEMINI_KEY"
  }'
```

---

## 🌐 Deploy to Render (Free)

1. Push this repo to GitHub
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your GitHub repo
4. Render auto-detects `render.yaml`
5. Add your API keys in Environment tab
6. Click Deploy → get a public URL in ~3 minutes

---

## 🗂 Project Structure

```
agentforge/
├── main.py                    # FastAPI app, CORS, router registration
├── requirements.txt           # All dependencies
├── render.yaml                # One-click Render deployment
├── .env.example               # Environment variable template
├── schemas/
│   └── models.py              # All Pydantic request/response schemas
├── agents/
│   ├── llm_factory.py         # LLM provider abstraction (Gemini/Groq/OpenAI)
│   ├── langchain_agent.py     # LangChain ReAct runner
│   ├── crewai_agent.py        # CrewAI multi-agent runner
│   ├── autogen_agent.py       # AutoGen conversation runner
│   └── llamaindex_agent.py    # LlamaIndex RAG + agent runner
└── routers/
    ├── health_router.py
    ├── langchain_router.py
    ├── crewai_router.py
    ├── autogen_router.py
    └── llamaindex_router.py
```

---

## 💼 Portfolio Talking Points

- Built a **unified agentic AI platform** supporting 4 frameworks
- Designed a **provider-agnostic LLM abstraction** (swap Gemini/Groq/OpenAI in one line)
- Implemented **multi-agent orchestration** (sequential crews, group chats)
- Built **RAG pipelines** with free HuggingFace embeddings
- Deployed a **production FastAPI service** with auto-docs on Render

---

## 📄 License

MIT — use freely, star if it helped! ⭐
