# Mana Kirana AI

A local, free-to-use kirana shop assistant built with FastAPI, MCP, JSON storage, and a responsive multilingual web UI.

## Features

- Server-approved billing with exact backend prices and atomic inventory updates
- MCP server with exactly four core tools
- Gemini and Groq optional providers with deterministic fallback
- Telugu, Hindi, Tamil, and English UI and request handling
- Low-stock alerts, supplier WhatsApp drafts, sales summaries, khata, expiry alerts
- Browser voice input and image upload safeguards
- Demo reset and automated API/core tests

## Architecture

```text
Browser UI -> FastAPI REST API -> Agent Orchestrator -> MCP Client
                                      |                  |
                                      |                  -> 4 MCP tools
                                      -> Deterministic safety parser
                                      -> Gemini / Groq optional providers

MCP tools -> inventory / billing / sales services -> atomic JSON data
```

## MCP tools

| Tool | Purpose |
|---|---|
| `check_stock` | Search a product and return stock, unit, price, and reorder level |
| `create_bill` | Validate quantities/prices and create an approval-only pending bill |
| `low_stock` | Return below-reorder products and restock suggestions |
| `sales_summary` | Return revenue, cost, profit, bill count, and top products |

No stock or sale is committed by `create_bill`. Only `POST /approve` commits an approved, revalidated transaction.

## Installation

Python 3.12 is recommended.

```powershell
cd "C:\Projects\Kirana shop assitant\kirana-shop-assistant"
py -3.12 -m venv .venv
& ".venv\Scripts\Activate.ps1"
pip install -r requirements.txt
copy .env.example .env
```

Never add real credentials to committed files. `.env` is ignored. Leave keys blank to use deterministic operation.

## Configuration

```text
GEMINI_API_KEY=
GROQ_API_KEY=
GEMINI_MODEL=gemini-1.5-flash
GROQ_MODEL=openai/gpt-oss-20b
APP_ENV=development
```

Gemini and Groq integrations are optional. Stock, billing, low-stock, sales, khata, and expiry continue without credentials. If the configured Groq model has been retired, the agent retries the available `openai/gpt-oss-20b` and `qwen/qwen3.8-27b` model IDs without changing `.env`.
At startup, provider settings are read (without modifying files) in this order: the project's `.env`, the workspace `.env`, then `C:\Projects\RythuMitra\.env`. If no credentials are found, place a local `.env` beside `main.py` in `kirana-shop-assistant\`.

## Start

```powershell
cd "C:\Projects\Kirana shop assitant\kirana-shop-assistant"
& "C:\Users\gopal_ft60ifm\AppData\Local\Programs\Python\Python312\python.exe" -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`.

MCP server:

```powershell
& "C:\Users\gopal_ft60ifm\AppData\Local\Programs\Python\Python312\python.exe" server.py
```

Health check: `http://127.0.0.1:8000/health`

## API

- `GET /health`
- `GET /tools`
- `POST /chat`
- `POST /approve`
- `GET /stock`
- `GET /low-stock`
- `GET /sales-summary`
- `GET /expiry-alerts`
- `GET /khata`
- `POST /khata`
- `POST /khata/payment`
- `POST /photo`
- `POST /inventory/restock`
- `POST /demo-reset`
- `GET /supplier-draft`

## Demo flow

1. Select a language.
2. Click **Bill Demo Rs225**, then approve the pending receipt.
3. Check updated stock.
4. Click **Low Stock** and **Supplier Draft**.
5. Ask for today's sales or Ramesh's khata.
6. Request **100 kg rice** or a 1000 kg bill to verify stock rejection.
7. Use **Demo Reset** to restore the initial 20 products.

## Tests

```powershell
& "C:\Users\gopal_ft60ifm\AppData\Local\Programs\Python\Python312\python.exe" -m pytest -q
```

Tests are isolated against the demo JSON files and reset seed state before each test module setup.

## Data model

JSON files live in `data/`: `products.json`, `sales.json`, `khata.json`, and temporary `pending_bills.json`. Important writes use temporary-file atomic replacement and backups.
