# RUNBOOKS - LangGraph MCP Tools with Cost Tracking

## Common Issues and Fixes

### "Wrong Tool Selected"
**Symptoms**: Agent uses inappropriate tool for the task

**Debug Steps**:
1. Check task analysis:
```python
# Add to analyze_task node
print(f"Task: {task}")
print(f"Selected tools: {tools_needed}")
print(f"Reasoning: {reasoning}")
```

2. Review tool descriptions in prompt
3. Check if task ambiguous

**Common Fixes**:
- Make tool descriptions more specific
- Add examples to tool selection prompt
- Implement tool fallback logic

### "High Cost Observed"
**Symptoms**: A task or specific tool call appears unusually expensive

**Debug Steps**:
1. Check current spending:
```bash
curl localhost:8000/costs
```

2. Review cost calculation:
```python
# In cost_tracker.py
print(f"Operation cost: {cost}")
print(f"Daily total: {daily_total}")
```

**Common Actions**:
- Review tool selection reasoning for unnecessary steps
- Prefer the smallest adequate GPT‑4 model for the step
- Adjust prompts to reduce unnecessary verbosity

### "Tool Execution Failed"
**Symptoms**: Tool returns error or unexpected result

**Debug Steps**:
1. Test tool directly:
```python
from src.tools import calculator
result = calculator.execute(numbers=[1,2,3], operation="sum")
print(result)
```

2. Check tool parameters:
```python
# Add validation
print(f"Tool: {tool_name}")
print(f"Params: {params}")
```

**Common Fixes**:
- Validate parameters before execution
- Add error handling in tool
- Provide clearer parameter schema

## Performance Issues

### Slow Tool Execution
**Target**: <1 second per tool

**Debug**:
```python
import time
for tool in execution_path:
    start = time.time()
    result = tool.execute(**params)
    print(f"{tool.name}: {time.time() - start}s")
```

**Fixes**:
- Run independent tools in parallel
- Timeout long-running tools

### High Costs
**Monitor daily costs**:
```sql
SELECT date, total_cost, operation_count 
FROM daily_costs 
ORDER BY date DESC 
LIMIT 7;
```

**Reduce costs**:
- Prefer the smallest adequate GPT‑4 model
- Batch similar requests

## MCP Protocol Issues

### Tool Registration Failed
```python
# Check MCP server
from src.mcp import registry
print(f"Registered tools: {registry.list_tools()}")
```

### Protocol Version Mismatch
```python
# Verify MCP version
from src.mcp import protocol
print(f"Protocol version: {protocol.VERSION}")
```

## Database Issues

### SQLite Locked
```bash
# Reset database
rm data/costs.db
python scripts/setup.sh
```

### Cost History Missing
```sql
-- Check database integrity
SELECT COUNT(*) FROM operations;
SELECT COUNT(*) FROM daily_costs;
```

## Validation Checklist

After changes, verify:
```bash
# 1. List available tools
curl localhost:8000/tools

# 2. Execute simple task
curl -X POST localhost:8000/execute \
  -d '{"task":"Calculate sum of 1, 2, 3"}'

# 3. Check cost tracking
curl localhost:8000/costs

# 4. Verify cost in response
# Response should have cost.total and cost.breakdown
```

## Emergency Procedures

### Reset Daily Spending
```sql
-- Use only for testing
UPDATE daily_costs 
SET total_cost = 0 
WHERE date = DATE('now');
```

### Disable Expensive Tools
```python
# In config.py temporarily
DISABLED_TOOLS = ["web_search"]  # High cost tool
```

