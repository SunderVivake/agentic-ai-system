"""
FastAPI web server that exposes the agent over HTTP.

Endpoints:
  GET  /         -> tiny info page
  GET  /health   -> health check (used by Docker / load balancers)
  POST /chat     -> send a message, get the agent's answer
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.agent import build_agent

app = FastAPI(title="Beginner LangChain Agent", version="1.0.0")

# Folder that holds the chat web page (app/static/index.html).
STATIC_DIR = Path(__file__).parent / "static"

# Build the agent once when the server starts (not on every request).
agent = build_agent()


class ChatRequest(BaseModel):
    """The JSON body the user sends to /chat."""
    message: str


@app.get("/")
def root():
    """Serve the simple HTML chat page."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/info")
def info():
    return {
        "message": "Beginner LangChain Agent is running.",
        "how_to_use": "POST your question to /chat as JSON: {\"message\": \"...\"}",
        "tools": ["calculator", "current_datetime", "text_stats",
                  "text_transform", "random_number"],
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat(request: ChatRequest):
    """Send a message to the agent and return its answer."""
    result = agent.invoke({"input": request.message})
    return {"response": result["output"]}
