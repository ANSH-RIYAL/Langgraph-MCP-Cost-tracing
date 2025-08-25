# STRUCTURE - LangGraph MCP Tools with Cost Tracking

## Directory Layout
```
langgraph-mcp-tools/
├── src/
│   ├── tools/
│   │   ├── base.py           # MCP tool interface
│   │   ├── calculator.py     # Math operations tool
│   │   ├── summarizer.py     # Text summarization tool
│   │   ├── sql_query.py      # Database query tool
│   │   ├── web_search.py     # Web search tool
│   │   └── analyzer.py       # Data analysis tool
│   │
│   ├── mcp/
│   │   ├── server.py         # MCP protocol server
│   │   ├── registry.py       # Tool registration
│   │   └── protocol.py       # MCP message handling
│   │
│   ├── agent/
│   │   ├── workflow.py       # LangGraph definition
│   │   ├── nodes.py          # Plan, Execute, Summarize
│   │   ├── state.py          # Workflow state schema
│   │   └── tool_selector.py  # Logic for choosing tools
│   │
│   ├── cost/
│   │   ├── tracker.py        # Cost calculation
│   │   ├── models.py         # Pricing models
│   │   └── database.py       # SQLite storage
│   │
│   ├── api/
│   │   ├── main.py          # FastAPI app
│   │   ├── execute.py       # POST /execute endpoint
│   │   └── costs.py         # GET /costs endpoint
│   │
│   └── config.py            # Settings and pricing
│
├── data/
│   └── costs.db             # SQLite cost history
│
├── scripts/
│   ├── setup.sh            # Initialize database
│   └── test_tools.py       # Tool validation
│
├── requirements.txt        
├── .env.example
├── .env
├── CHANGELOG.md
└── README.md
```

## API Endpoints

### POST /execute
Execute a task using available tools.

**Request:**
```json
{
  "task": "Calculate the average of these numbers: 15, 23, 31, 19, 27"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "result": "The average is 23.0",
    "tools_used": ["calculator"],
    "execution_path": [
      {
        "tool": "calculator",
        "input": {"numbers": [15, 23, 31, 19, 27], "operation": "average"},
        "output": 23.0,
        "cost": 0.001
      }
    ]
  },
  "cost": {
    "total": 0.012,
    "breakdown": {
      "llm": 0.011,
      "calculator": 0.001
    }
  }
}
```

### GET /costs
Get cost history and current spending.

**Response:**
```json
{
  "success": true,
  "data": {
    "today": 2.45,
    "week": 8.67,
    "month": 45.23,
    "recent_operations": [
      {
        "timestamp": "2025-01-20T10:30:00Z",
        "task": "Calculate average",
        "tools": ["calculator"],
        "model": "gpt-4o-mini",
        "input_tokens": 145,
        "output_tokens": 42,
        "cost": 0.012
      }
    ]
  }
}
```

### GET /tools
List available tools and their costs.

**Response:**
```json
{
  "success": true,
  "data": {
    "tools": [
      {
        "name": "calculator",
        "description": "Perform mathematical operations",
        "cost_per_use": 0.001,
        "parameters": {
          "numbers": "array of numbers",
          "operation": "sum|average|min|max|variance"
        }
      },
      {
        "name": "summarizer",
        "description": "Summarize long text",
        "cost_per_use": 0.005,
        "parameters": {
          "text": "string",
          "max_length": "integer"
        }
      }
    ]
  }
}
```

## MCP Tool Definition
```python
class MCPTool:
    """Base class for MCP-compliant tools"""
    
    name: str
    description: str
    parameters_schema: dict  # JSON Schema
    cost_per_use: float
    
    async def execute(self, **params) -> dict:
        """Execute tool and return result"""
        return {
            "success": True,
            "result": ...,
            "cost": self.cost_per_use
        }
```

## LangGraph Workflow Structure
```python
# State definition
class ToolState(TypedDict):
    task: str
    plan: List[str]  # Tools to use
    executions: List[Dict]  # Tool results
    final_result: str
    total_cost: float
    cost_breakdown: Dict[str, float]

# Node functions
def analyze_task(state): 
    """Determine which tools are needed"""
    
def execute_tools(state):
    """Run selected tools in sequence"""
    
def summarize_results(state):
    """Combine tool outputs into final answer"""
    
def track_costs(state):
    """Update cost tracking"""

# Graph construction
workflow = StateGraph(ToolState)
workflow.add_node("analyze", analyze_task)
workflow.add_node("execute", execute_tools)
workflow.add_node("summarize", summarize_results)
workflow.add_node("track_cost", track_costs)

# Edges
workflow.add_edge(START, "analyze")
workflow.add_edge("analyze", "execute")
workflow.add_edge("execute", "summarize")
workflow.add_edge("summarize", "track_cost")
workflow.add_edge("track_cost", END)
```

## Cost Database Schema
```sql
CREATE TABLE operations (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    task TEXT,
    tools_used TEXT,  -- JSON array
    total_cost REAL,
    cost_breakdown TEXT,  -- JSON object
    execution_time_ms INTEGER
);

CREATE TABLE daily_costs (
    date DATE PRIMARY KEY,
    total_cost REAL,
    operation_count INTEGER
);
```

## Configuration
```python
# config.py
class Config:
    # Model pricing (per 1k tokens)
    GPT4_INPUT_COST = 0.010   # example placeholders; adjust to current pricing
    GPT4_OUTPUT_COST = 0.030  # example placeholders; adjust to current pricing
    
    # Tool costs (flat per use, excluding LLM tokens where applicable)
    TOOL_COSTS = {
        "calculator": 0.001,
        "summarizer": 0.005,
        "sql_query": 0.002,
        "web_search": 0.010,
        "analyzer": 0.003
    }
```