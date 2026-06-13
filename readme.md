# AgentSet

AgentSet is a full-stack agentic AI demo platform with two parts:

- `agentset/` - a FastAPI backend that exposes agent runners and context APIs
- `agentset-frontend/` - a Next.js frontend for using the backend in a browser

It is designed to showcase multiple agent frameworks behind one interface:

- LangChain for tool-using agents
- CrewAI for multi-agent task pipelines
- AutoGen for agent conversations
- LlamaIndex for RAG and document chat

## What the code does

The backend in `agentset/` provides:

- authentication endpoints for register, login, logout, and profile lookup
- saved context APIs for storing and restoring agent configurations
- execution endpoints for LangChain, CrewAI, AutoGen, and LlamaIndex workflows
- a SQLite database for users, sessions, and saved contexts

The frontend in `agentset-frontend/` provides:

- a web UI for signing in and registering
- forms for launching each agent framework
- a sidebar for workspaces and saved contexts
- a browser-based way to send requests to the FastAPI backend

## Requirements

- Python 3.11+
- Node.js 20+
- npm

## How to run the backend

Open a terminal in the repository root and run:

```powershell
Set-Location d:\AgentSet\agentset
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

The API will be available at `http://127.0.0.1:8000` and the docs at `http://127.0.0.1:8000/docs`.

## How to run the frontend

Open a second terminal and run:

```powershell
Set-Location d:\AgentSet\agentset-frontend
npm install
npm run dev
```

The app will be available at `http://localhost:3000`.

If the frontend needs the backend URL, set it in `agentset-frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

## Main API routes

- `GET /` - platform info
- `GET /health` - health check
- `POST /auth/register` - create an account
- `POST /auth/login` - create a session token
- `POST /langchain/run` - run a LangChain agent
- `POST /crewai/run` - run a CrewAI workflow
- `POST /autogen/run` - run an AutoGen conversation
- `POST /llamaindex/run` - run a LlamaIndex RAG or chat workflow

## Project structure

```text
AgentSet/
├── agentset/
│   ├── main.py
│   ├── database.py
│   ├── routers/
│   ├── agents/
│   ├── schemas/
│   └── utils/
└── agentset-frontend/
    ├── src/app/
    ├── src/components/
    └── src/lib/
```

## About

This project is a portfolio-style foundation for experimenting with agent workflows in one place. The backend centralizes orchestration and persistence, while the frontend gives a simple UI for launching tasks and reviewing results.