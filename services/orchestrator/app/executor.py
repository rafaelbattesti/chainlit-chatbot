from __future__ import annotations

import json
import logging
import os
from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater
from a2a.types import Part, TextPart

from app.logs import log_function
from app.workflow import run_workflow

logger = logging.getLogger("a2a-orchestrator.executor")
PAYLOAD_DIR = Path(os.getenv("PAYLOAD_DIR", "payloads"))


def save_payload(file_name: str, payload: dict) -> None:
    try:
        PAYLOAD_DIR.mkdir(parents=True, exist_ok=True)
        file_path = PAYLOAD_DIR / file_name
        records = []

        try:
            records_payload = json.loads(file_path.read_text(encoding="utf-8"))
            records = records_payload if isinstance(records_payload, list) else [records_payload]
        except Exception:
            records = []

        records.append(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "payload": payload,
            }
        )
        file_path.write_text(f"{json.dumps(records, indent=2)}\n", encoding="utf-8")
    except Exception:
        logger.exception("Failed to save payload file=%s", file_name)


def context_payload(context: RequestContext, user_input: str) -> dict:
    return {
        "observer": "orchestrator",
        "task_id": getattr(context, "task_id", None),
        "context_id": getattr(context, "context_id", None),
        "user_input": user_input,
    }


def chunk_text(text: str, chunk_size: int = 32) -> Iterable[str]:
    if not text:
        return []
    return (text[index : index + chunk_size] for index in range(0, len(text), chunk_size))


def text_part(text: str) -> Part:
    return Part(root=TextPart(text=text))


class LangGraphA2AExecutor(AgentExecutor):
    @log_function
    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        updater = TaskUpdater(
            event_queue=event_queue,
            task_id=context.task_id,
            context_id=context.context_id,
        )

        try:
            user_input = context.get_user_input()
            save_payload(
                "next_js_server_to_orchestrator.json",
                context_payload(context, user_input),
            )

            await updater.start_work()
            response = await run_workflow(user_input)
            save_payload(
                "orchestrator_to_next_js_server.json",
                {
                    **context_payload(context, user_input),
                    "response": response,
                },
            )

            chunks = list(chunk_text(response))
            for index, chunk in enumerate(chunks):
                await updater.add_artifact(
                    parts=[text_part(chunk)],
                    artifact_id="response",
                    name="response",
                    append=index > 0,
                    last_chunk=index == len(chunks) - 1,
                )
            await updater.complete()
        except Exception:
            logger.exception("A2A executor failed")
            await updater.failed(
                updater.new_agent_message(
                    [
                        text_part(
                            "The orchestrator failed while processing the request."
                        )
                    ]
                )
            )

    @log_function
    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        updater = TaskUpdater(
            event_queue=event_queue,
            task_id=context.task_id,
            context_id=context.context_id,
        )
        await updater.cancel(updater.new_agent_message([text_part("Canceled.")]))
