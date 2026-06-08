from __future__ import annotations

import os
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.logs import log_function


class OrchestratorState(TypedDict):
    message: str
    response: str


@log_function
def answer(state: OrchestratorState) -> dict[str, str]:
    prefix = os.getenv("ORCHESTRATOR_RESPONSE_PREFIX", "I received:")
    message = state["message"].strip()
    return {"response": f"{prefix} {message}" if message else prefix}


@log_function
def build_workflow():
    graph = StateGraph(OrchestratorState)
    graph.add_node("answer", answer)
    graph.add_edge(START, "answer")
    graph.add_edge("answer", END)
    return graph.compile()


WORKFLOW = build_workflow()


@log_function
async def run_workflow(message: str) -> str:
    result = await WORKFLOW.ainvoke({"message": message, "response": ""})
    return result["response"]
