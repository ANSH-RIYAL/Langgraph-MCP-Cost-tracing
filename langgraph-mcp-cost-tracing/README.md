# LangGraph MCP Cost Tracing

A minimal but complete MCP tool system with cost monitoring:
- 5 tools (calculator, summarizer, sql_query, web_search, analyzer)
- FastAPI endpoints: /tools, /execute, /costs
- SQLite-backed cost history with model/tokens per call
- Monitoring-only (no enforcement)

## Project layout

```
langgraph-mcp-cost-tracing/
├── src/
│   ├── tools/
│   │   ├── base.py
│   │   ├── calculator.py
│   │   ├── summarizer.py
│   │   ├── sql_query.py
│   │   ├── web_search.py
│   │   └── analyzer.py
│   ├── mcp/
│   │   ├── server.py
│   │   ├── registry.py
│   │   └── protocol.py
│   ├── agent/
│   │   └── tool_selector.py
│   ├── cost/
│   │   ├── tracker.py
│   │   ├── models.py
│   │   └── database.py
│   └── api/
│       └── main.py
├── data/
│   └── costs.db (created at runtime)
├── scripts/
│   └── test_tools.py
├── requirements.txt
└── .env
```

## Setup

1) Python 3.10+ and virtualenv
```bash
cd langgraph-mcp-cost-tracing
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2) Environment
```bash
cp .env .env.backup || true
# Or create .env.example and fill keys
# Required:
# OPENAI_API_KEY=sk-...
# SERPAPI_API_KEY=...
```

3) Run server
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

## Routes and usage

- GET /tools: list tools and costs
```bash
curl http://localhost:8000/tools | python -m json.tool
```

- POST /execute: run a task
```bash
curl -s -H 'Content-Type: application/json' \
  -d '{"task":"What is the sum of 10, 20, 30?"}' \
  http://localhost:8000/execute | python -m json.tool
```
Example result (real):
```json
{
  "success": true,
  "data": {
    "result": "The sum of 10, 20, and 30 is 60.",
    "tools_used": ["calculator"],
    "execution_path": [{"tool":"calculator","cost":0.001}]
  },
  "cost": {"total": 0.00237, "breakdown": {"calculator": 0.001, "llm_input": 0.00089, "llm_output": 0.00048}}
}
```

- GET /costs: monitoring summary
```bash
curl http://localhost:8000/costs | python -m json.tool
```
Example (real):
```json
{
  "success": true,
  "data": {
    "today": 0.01079,
    "week": 0.01079,
    "month": 0.01079,
    "recent_operations": [
      {
        "task": "Calculate the average of 5, 10, 15",
        "tools": ["calculator"],
        "model": "gpt-4o",
        "input_tokens": 88,
        "output_tokens": 18,
        "cost": 0.00242
      }
    ]
  }
}
```

## Add a new tool
- Create `src/tools/my_tool.py` implementing `MCPTool`
- Register in `src/mcp/registry.py`
- Restart server; verify via `GET /tools`

## Inference notes
- Tasks are analyzed and combined via GPT‑4o.
- Costs include per-tool flat overhead plus LLM token costs.
- Monitoring only, no blocking.
