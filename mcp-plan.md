# PLAN - LangGraph MCP Tools with Cost Tracking

## Overview
Build a working MCP tool system with cost tracking in 10 days. Focus on getting tools working individually, then orchestration, then cost tracking.

## Phase 1: Basic Tools (Days 1-3)
**Goal**: Create individual tools that work standalone

### Day 1: Setup and First Tool
- [ ] Create project structure from STRUCTURE.md
- [ ] Setup FastAPI skeleton
- [ ] Build calculator tool with basic operations
- [ ] Test calculator manually
- [ ] Create tool base class

**Validation**:
```python
from src.tools import calculator
result = calculator.execute(numbers=[1,2,3], operation="sum")
assert result["result"] == 6
```

### Day 2: More Tools
- [ ] Implement summarizer tool
- [ ] Implement SQL query tool (with SQLite)
- [ ] Add parameter validation
- [ ] Create tool registry

### Day 3: Remaining Tools
- [ ] Implement web search (can mock for now)
- [ ] Implement data analyzer
- [ ] Test all tools individually
- [ ] Document tool interfaces

**Validation**:
```python
# Each tool should work standalone
for tool in [calculator, summarizer, sql_query, analyzer]:
    result = tool.execute(**test_params)
    assert result["success"]
```

## Phase 2: MCP Protocol (Days 4-5)
**Goal**: Implement MCP server and protocol

### Day 4: MCP Server
- [ ] Create MCP server structure
- [ ] Implement tool registration
- [ ] Add protocol message handling
- [ ] Create tool discovery endpoint

### Day 5: MCP Integration
- [ ] Connect tools to MCP server
- [ ] Implement execute_tool method
- [ ] Add parameter validation via MCP
- [ ] Test protocol compliance

**Validation**:
```bash
curl localhost:8000/tools
# Should list all registered tools with MCP format
```

## Phase 3: LangGraph Agent (Days 6-7)
**Goal**: Build agent that selects and executes tools

### Day 6: Workflow Setup
- [ ] Define ToolState schema
- [ ] Create analyze_task node
- [ ] Create execute_tools node
- [ ] Create summarize_results node
- [ ] Connect nodes with edges

### Day 7: Tool Selection Logic
- [ ] Implement task analysis with LLM
- [ ] Add tool selection logic
- [ ] Handle multi-tool scenarios
- [ ] Test with various tasks

**Validation**:
```bash
curl -X POST localhost:8000/execute \
  -d '{"task":"Calculate sum of 5 and 10"}'
# Should use calculator tool and return 15
```

## Phase 4: Cost Tracking (Days 8-10)
**Goal**: Add comprehensive cost monitoring and reporting (no enforcement)

### Day 8: Cost Infrastructure
- [ ] Setup SQLite database
- [ ] Create cost models for each tool
- [ ] Implement token counting
- [ ] Add cost calculation functions

### Day 9: Integration
- [ ] Add cost tracking to workflow
- [ ] Create costs endpoint
- [ ] Add cost to responses
- [ ] Store model and token usage per operation
- [ ] Add recent operations listing in costs

### Day 10: Polish
- [ ] Add cost summary reporting
- [ ] Create basic cost history view
- [ ] Validate monitoring under load
- [ ] Write documentation

**Final Validation**:
```bash
# Execute task
curl -X POST localhost:8000/execute \
  -d '{"task":"Calculate average of 1,2,3,4,5"}'
# Response must include cost breakdown

# Check costs
curl localhost:8000/costs
# Should show daily total and history
```

## Daily Debug Pattern
```python
# Add temporarily during development
def debug_execution(state, node_name):
    print(f"\n=== {node_name} ===")
    print(f"Task: {state.get('task', 'N/A')}")
    print(f"Tools planned: {state.get('plan', [])}")
    print(f"Executions so far: {len(state.get('executions', []))}")
    print(f"Current cost: ${state.get('total_cost', 0):.3f}")
```

## Testing Approach
Each day, test with these queries:
```python
test_tasks = [
    "Calculate sum of 10 and 20",  # Single tool
    "What is the average of 5,10,15 and explain what average means",  # Multi-tool
    "What is 2+2",  # No tool needed
    "Search for Python tutorials",  # Expensive tool
]
```

## What to Skip (Not MVP)
- Complex tool chaining
- Parallel tool execution
- Tool result caching (beyond basic)
- Advanced cost optimization
- Historical analytics
- Tool versioning
- Custom tool creation UI

## Success Criteria
The system is ready when:
1. All 5 tools work individually
2. MCP protocol properly implemented
3. Agent selects appropriate tools
4. Costs tracked accurately
5. Monitoring surfaces tool/model usage and recent operations
6. Another engineer can add a new tool easily

## Post-MVP Ideas
- Add more tools (image generation, file operations)
- Implement tool result caching
- Create cost optimization strategies
- Add parallel execution for independent tools
- Build analytics dashboard