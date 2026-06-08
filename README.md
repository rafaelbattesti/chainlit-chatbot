# AI SDK + Agentgateway + A2A Orchestrator

This repo is a minimal vertical slice for a browser chat UI served by Next.js, protected by solo.io agentgateway, and connected to an A2A orchestrator through the AI SDK.

Request path:

```text
Browser
  -> solo.io agentgateway HTTP listener
  -> Next.js app
  -> AI SDK /api/chat route
  -> a2a-ai-provider
  -> solo.io agentgateway A2A listener
  -> orchestrator
  -> A2A SDK 0.3 route
  -> LangGraph workflow
```

The orchestrator serves:

- `GET /health`
- `GET /.well-known/agent-card.json`
- `POST /` for A2A JSON-RPC 0.3

## Run

```bash
docker compose up --build
```

Open:

- Chat UI through agentgateway: http://localhost:3200
- Agentgateway admin UI: http://localhost:15000/ui

## Services

- `apps/web`: Next.js UI served through agentgateway.
- `agentgateway/config.yaml`: Exposes the browser-facing web route and an internal A2A route to the orchestrator.
- `services/orchestrator`: A2A 0.3 server backed by a LangGraph workflow.
