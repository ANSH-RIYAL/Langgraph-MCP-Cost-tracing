# FOUNDATION - LangGraph MCP Tools with Cost Tracking

## What This Is
A practical implementation of Model Context Protocol (MCP) with LangGraph that tracks costs for every tool use and LLM call. This shows how to build agents that can use multiple tools while keeping track of spending.

## Core Problem It Solves
"Our AI agent is calling expensive APIs and we have no idea how much we're spending until the bill arrives" - Every team using LLM agents

This template ensures:
- Every tool call is tracked with its cost
- You can set spending limits
- The agent selects appropriate tools for each task
- You see exactly what was called and why

## Build Philosophy
- **Cost Awareness**: Every operation has a price, track it
- **Tool Simplicity**: Each tool does one thing well
- **MCP Standard**: Follow the protocol for future compatibility
- **Transparent Execution**: See which tools were called in what order

## Technical Stack (Immutable)
- **LangGraph**: Orchestrates tool selection and execution
- **MCP Server**: Handles tool registration and protocol
- **FastAPI**: Simple REST API  
- **OpenAI**: LLM for decision making (GPT-4 family; appropriate model per task)
- **SQLite**: Store cost history (simple, no setup)

## Invariants (Do Not Change)
- Every response includes `total_cost` and `cost_breakdown`
- Tools are registered via MCP protocol
- Each tool execution is logged with timestamp and cost (tool name, model, tokens)
- No hard spend limits; cost is monitored and reported (no blocking)
- Response format is always `{ success, data, error, cost }`

## Decision Log
`2025-01 | MCP for tool protocol | Industry standard emerging | Immutable`
`2025-01 | Cost tracking mandatory | Prevent bill surprises | Immutable`
`2025-01 | SQLite for cost history | Zero setup needed | Tentative`
`2025-01 | Monitoring-only (no hard limits) | Measure first | Immutable`

## Available Tools
1. **Calculator**: Math operations on data
2. **Summarizer**: Condense long text
3. **SQL Query**: Safe read-only database queries
4. **Web Search**: Get current information
5. **Data Analyzer**: Basic statistics on datasets

Each tool has a cost model based on usage.

## What We're NOT Building
- No RAG system (separate concern)
- No document storage
- No complex agent behaviors
- No fine-tuning
- No authentication (add your own)

## Success Metrics
A tool request should:
1. Select the appropriate tool(s) for the task
2. Execute tools in logical order
3. Track cost for each operation
4. Return results with cost breakdown
5. Provide transparent cost monitoring (no enforcement or blocking)