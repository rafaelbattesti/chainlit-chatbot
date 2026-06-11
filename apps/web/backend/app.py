import os

from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware

from chainlit.user import User
from chainlit.utils import mount_chainlit


def cors_allow_origins() -> list[str]:
    raw_origins = os.getenv("CORS_ALLOW_ORIGINS", "http://localhost:5173")
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_allow_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


mount_chainlit(app=app, target="cl_app.py", path="/chat")
