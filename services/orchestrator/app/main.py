from __future__ import annotations

import os

from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
from dotenv import load_dotenv
from starlette.applications import Starlette
from starlette.responses import JSONResponse

from app.executor import LangGraphA2AExecutor
from app.logs import log_function

load_dotenv()


@log_function
def build_agent_card() -> AgentCard:
    skill = AgentSkill(
        id="orchestrate",
        name="Orchestrate",
        description="Run the LangGraph orchestrator workflow.",
        tags=["orchestrator", "langgraph"],
        examples=["the quick brown fox"],
    )

    return AgentCard(
        name=os.getenv("A2A_AGENT_NAME", "orchestrator"),
        description="Internal A2A orchestrator backed by a LangGraph workflow.",
        url=os.getenv("A2A_AGENT_URL", "http://orchestrator:9999"),
        version=os.getenv("A2A_AGENT_VERSION", "1.0.0"),
        capabilities=AgentCapabilities(streaming=True),
        default_input_modes=["text"],
        default_output_modes=["text"],
        skills=[skill],
    )


@log_function
def build_request_handler() -> DefaultRequestHandler:
    return DefaultRequestHandler(
        agent_executor=LangGraphA2AExecutor(),
        task_store=InMemoryTaskStore(),
    )


@log_function
async def health(_request) -> JSONResponse:
    return JSONResponse({"status": "ok"})


@log_function
def build_app() -> Starlette:
    server = A2AStarletteApplication(
        agent_card=build_agent_card(),
        http_handler=build_request_handler(),
    )
    app = server.build()
    app.add_route("/health", health, methods=["GET"])
    return app


app = build_app()
