from pathlib import Path

import requests
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .agent import SupportAgent
from .config import settings
from .memory import ConversationMemory
from .mock_data import MOCK_ORDER_DB

app = FastAPI(title="Agentic RAG Customer Support Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

memory = ConversationMemory()
agent = SupportAgent(memory=memory)
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str


class OrderSummary(BaseModel):
    order_id: str
    item_summary: str
    status: str
    location: str
    eta: str
    carrier: str
    last_update: str
    total: str
    shipping_updates: str


class OllamaStatusResponse(BaseModel):
    connected: bool
    model: str
    model_available: bool
    status: str
    detail: str


@app.get("/")
def index() -> FileResponse:
    static_file = Path(__file__).parent / "static" / "index.html"
    return FileResponse(static_file)


@app.get("/orders")
def orders_page() -> FileResponse:
    static_file = Path(__file__).parent / "static" / "orders.html"
    return FileResponse(static_file)


@app.get("/api/orders", response_model=list[OrderSummary])
def list_orders() -> list[OrderSummary]:
    orders: list[OrderSummary] = []
    for order_id, data in MOCK_ORDER_DB.items():
        orders.append(
            OrderSummary(
                order_id=order_id,
                item_summary=data["item_summary"],
                status=data["status"],
                location=data["location"],
                eta=data["eta"],
                carrier=data["carrier"],
                last_update=data["last_update"],
                total=data["total"],
                shipping_updates=data["shipping_updates"],
            )
        )
    return orders


@app.get("/api/status/ollama", response_model=OllamaStatusResponse)
def ollama_status() -> OllamaStatusResponse:
    base_url = settings.ollama_base_url.rstrip("/")
    model = settings.ollama_model

    try:
        response = requests.get(f"{base_url}/api/tags", timeout=6)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        return OllamaStatusResponse(
            connected=False,
            model=model,
            model_available=False,
            status="offline",
            detail=f"Unable to reach Ollama at {base_url}: {exc}",
        )

    models = payload.get("models", [])
    model_names = [entry.get("name", "") for entry in models]
    model_available = any(name == model or name.startswith(f"{model}:") for name in model_names)

    if model_available:
        return OllamaStatusResponse(
            connected=True,
            model=model,
            model_available=True,
            status="ok",
            detail=f"Connected to Ollama and model '{model}' is available.",
        )

    return OllamaStatusResponse(
        connected=True,
        model=model,
        model_available=False,
        status="model_missing",
        detail=(
            f"Connected to Ollama, but model '{model}' was not found. "
            f"Run 'ollama pull {model}'."
        ),
    )


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    response_text = agent.respond(payload.message)
    return ChatResponse(response=response_text)
