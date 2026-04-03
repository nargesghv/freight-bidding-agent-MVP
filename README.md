# AMZ Freight Bidding Agent MVP

A Python + LangGraph project that turns a freight request into a structured quote in seconds.

This repo is built for the AMZ Prep take-home challenge and keeps the workflow practical:

- accept a freight request
- validate and normalize it
- collect mock carrier rates
- reject invalid or timed-out quotes
- select the lowest valid rate
- apply customer-specific markup
- return a structured quote payload

---

## Tech stack

- **Python 3.11+**
- **FastAPI** for the API layer
- **LangGraph** for workflow orchestration
- **Pydantic** for validation and typed models
- **python-dotenv** for runtime config

---

## Project structure

```bash
amz-freight-bidding-agent-langgraph-python/
├── examples/
│   └── sample_request.json
├── src/
│   ├── data/
│   │   └── mock_carriers.py
│   ├── graph/
│   │   ├── freight_agent.py
│   │   └── state.py
│   ├── nodes/
│   │   ├── collect_rates.py
│   │   ├── finalize_quote.py
│   │   ├── normalize_request.py
│   │   ├── select_best_quote.py
│   │   └── validate_request.py
│   ├── routes/
│   │   └── quote_routes.py
│   ├── services/
│   │   ├── carrier_service.py
│   │   ├── config.py
│   │   └── quote_service.py
│   ├── types/
│   │   ├── config.py
│   │   └── freight.py
│   ├── utils/
│   │   └── logger.py
│   ├── demo.py
│   └── server.py
├── .env.example
├── .gitignore
├── DOCUMENT.md
├── pyproject.toml
├── README.md
└── requirements.txt
```

---

## Agent workflow

```mermaid
flowchart TD
    A[Inbound freight request] --> B[Validate request]
    B -->|valid| C[Normalize shipment]
    B -->|invalid| X[Fail fast]
    C --> D[Collect carrier quotes]
    D --> E[Filter invalid or timed-out quotes]
    E --> F[Select lowest valid rate]
    F --> G[Apply markup rule]
    G --> H[Return structured quote]
```

---

## State model

The graph keeps shared state across all steps.

```python
{
    "input": {...},
    "normalized_request": {...},
    "carrier_quotes": [...],
    "invalid_quotes": [...],
    "selected_quote": {...},
    "final_quote": {...},
    "status": "quoted",
    "errors": [],
    "audit_trail": []
}
```

---

## Business rules

### Quote selection
- only valid quotes are considered
- invalid quotes are kept with rejection reasons
- the cheapest valid quote wins

### Markup rules
- standard customer: **10%**
- preferred customer: **5%**

### Example invalidation reasons
- unsupported cargo type
- shipment weight exceeds carrier limit
- carrier cannot meet the requested timeline
- carrier timeout

---

## Mock carriers

The repo includes four simulated carriers with different behaviors:

- **NorthStar Freight**: cheaper, lower weight cap
- **BlueRail Logistics**: broader cargo support, slower transit
- **RapidRoute Express**: fastest, more expensive
- **Titan Cargo**: wide support but intentionally times out in the MVP

---

## Getting started

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate it

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Copy environment variables

```bash
cp .env.example .env
```

### 5. Run the API

```bash
uvicorn src.server:app --reload --port 8000
```

The server will start on: `http://localhost:8000`

### 6. Run the demo script

```bash
python -m src.demo
```

---

## API usage

### Health check

```bash
curl http://localhost:8000/api/health
```

### Quote request

```bash
curl -X POST http://localhost:8000/api/quote \
  -H "Content-Type: application/json" \
  -d @examples/sample_request.json
```

---

## Example request

```json
{
  "origin": "Toronto, ON, Canada",
  "destination": "Mississauga, ON, Canada",
  "weight_kg": 420,
  "cargo_type": "general",
  "timeline_days": 3,
  "customer_tier": "preferred",
  "currency": "CAD"
}
```

## Example response

```json
{
  "request_id": "2e4afce8-a111-4a84-8d8f-b3e08a65fc4e",
  "shipment": {
    "origin": "Toronto, ON, Canada",
    "destination": "Mississauga, ON, Canada",
    "weight_kg": 420.0,
    "cargo_type": "general",
    "timeline_days": 3,
    "customer_tier": "preferred",
    "currency": "CAD",
    "request_id": "2e4afce8-a111-4a84-8d8f-b3e08a65fc4e",
    "lane": "Toronto, ON, Canada -> Mississauga, ON, Canada",
    "is_domestic": true
  },
  "quotes_received": 2,
  "valid_quotes": 2,
  "invalid_quotes": [
    {
      "carrier": "BlueRail Logistics",
      "reason": "cannot meet requested timeline of 3 day(s)"
    },
    {
      "carrier": "Titan Cargo",
      "reason": "carrier timed out after 2.5s"
    }
  ],
  "selected_quote": {
    "request_id": "2e4afce8-a111-4a84-8d8f-b3e08a65fc4e",
    "selected_carrier": "NorthStar Freight",
    "base_rate": 924.0,
    "markup_percent": 5.0,
    "final_rate": 970.2,
    "currency": "CAD",
    "estimated_transit_days": 3
  },
  "status": "quoted",
  "errors": [],
  "audit_trail": [
    "request_received",
    "request_validated",
    "request_normalized",
    "carrier_rates_collected",
    "best_quote_selected",
    "final_quote_ready"
  ]
}
```

---

## Next improvements

- add real carrier API adapters
- persist workflow state in Redis or Postgres
- add retry policies for transient provider errors
- ingest free-text or email freight requests
- add human review for zero-quote or expensive cases
- rank by reliability and SLA fit, not only lowest price
