# Agentic RAG Customer Support Assistant

A minimal, production-structured single-agent customer support app using FastAPI + local Ollama (`llama3`).

## Features

- `POST /chat` API for user support queries
- Single-agent orchestration with local Ollama model (`llama3` by default)
- Two tools:
- Three tools:
  - `get_order_status(order_id)` — returns `status`, `location`, and `eta` for an order.
  - `get_shipping_updates(order_id)` — returns short shipping/delay messages for an order.
  - `get_order_total(order_id)` — returns the total amount paid for an order (e.g. `$89.98`).
- Fallback routing if model does not issue tool calls
- Automatic retry without tool payload if current `llama3` tag does not support tools
- Lightweight memory of last 5 messages
- In-memory mock order database for a single customer account
- Split frontend pages:
  - Chat page at `GET /`
  - Orders page at `GET /orders`
- Ollama connection health API + header status chip (`online`, `model missing`, `offline`)
- Chat loading indicator (`Model is thinking...`) while waiting for responses

## Project Structure

```text
/project
  /app
    __init__.py
    main.py
    agent.py
    mock_data.py
    tools.py
    memory.py
    config.py
    /static
      index.html
      orders.html
      chat.js
      orders.js
      status.js
      styles.css
  requirements.txt
  README.md
```

## Prerequisites

1. Python 3.10+
2. Ollama installed and running locally
3. Pulled model (default: `llama3`)

Example:

```bash
ollama pull llama3
ollama serve
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

App endpoints:

- API docs: `http://127.0.0.1:8000/docs`
- Chat UI: `http://127.0.0.1:8000/`
- Orders UI: `http://127.0.0.1:8000/orders`

## API Endpoints

- `POST /chat` -> returns assistant response
- `GET /api/orders` -> returns all mock orders for the current user account
- `GET /api/status/ollama` -> returns Ollama connectivity + model availability

### `POST /chat` Example

### Request

```http
POST /chat
Content-Type: application/json

{
  "message": "Where is my order 123?"
}
```

### Response

```json
{
  "response": "Your order 123 is currently in transit in Kansas City, MO and is expected to arrive tomorrow by 8 PM."
}
```

### `GET /api/status/ollama` Example

```json
{
  "connected": true,
  "model": "llama3",
  "model_available": true,
  "status": "ok",
  "detail": "Connected to Ollama and model 'llama3' is available."
}
```

## Environment Variables

- `OLLAMA_BASE_URL` (default: `http://localhost:11434`)
- `OLLAMA_MODEL` (default: `llama3`)
- `MAX_MEMORY_MESSAGES` (default: `5`)

## How Agent Flow Works

1. User message is added to memory.
2. Agent sends system prompt + recent messages to Ollama with tool schemas.
3. If Ollama reports that the model does not support tools, the agent retries automatically without tools.
4. If model requests tools:
   - Agent executes tool functions.
   - Agent sends tool results back to Ollama.
   - Model generates final natural language answer.
5. If no tool call is made, fallback routing runs:
   - contains `order` -> order status tool
   - contains `delay` or `shipping` -> shipping updates tool
   - otherwise -> plain model response
6. Assistant response is stored in memory.

## Screenshots

App screenshots (UI):

![Chat UI screenshot](images/app-screenshot1.png)

![Orders page screenshot](images/app-screenshot2.png)
