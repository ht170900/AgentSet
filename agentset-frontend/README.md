# AgentForge — Frontend

Next.js 14 visual interface for the AgentForge backend.

## Quick Start

```bash
npm install
cp .env.example .env.local
# Edit .env.local → set NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
# → http://localhost:3000
```

## Deploy to Vercel (Free)

```bash
npm i -g vercel
vercel
# Set NEXT_PUBLIC_API_URL to your Render backend URL when prompted
```

Or connect your GitHub repo at vercel.com → import → done.

## Stack

- Next.js 14 App Router
- TypeScript
- Tailwind CSS
- Lucide icons

## Environment Variables

| Variable | Description |
|---|---|
| `NEXT_PUBLIC_API_URL` | FastAPI backend URL (local: `http://localhost:8000`) |
