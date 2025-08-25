# LangGraph MCP Cost Tracing (Knowledge Root)

This repository demonstrates MCP-based tools with cost tracing so teams can see exactly what an agent spent and why. The focus is on monitoring, not enforcement, with per-tool and per-LLM-call costs tracked.

See `langgraph-mcp-cost-tracing/` for the implementation. Below are quick test commands against a running local server on port 8000.

## Quick curl examples

List tools:

```bash
curl http://localhost:8000/tools | python -m json.tool
```

Simple execute (sum):

```bash
curl -s -H 'Content-Type: application/json' \
  -d '{"task":"What is the sum of 10, 20, 30?"}' \
  http://localhost:8000/execute | python -m json.tool
```

Costs summary:

```bash
curl http://localhost:8000/costs | python -m json.tool
```

For detailed setup, routes, and examples, see `langgraph-mcp-cost-tracing/README.md`.
