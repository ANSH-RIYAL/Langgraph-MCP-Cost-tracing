# REALITY_CHECKS - LangGraph MCP Tools with Cost Tracking

## Test Tasks and Expected Results

### Test 1: Simple Math
```json
{
  "task": "What is the sum of 10, 20, 30?",
  "expected": {
    "tools_used": ["calculator"],
    "result": "60"
  }
}
```

### Test 2: Multi-Tool Task
```json
{
  "task": "Calculate the average of 5, 10, 15, then summarize what an average means",
  "expected": {
    "tools_used": ["calculator", "summarizer"],
    "result_contains": ["10", "average", "mean"]
  }
}
```

### Test 3: No Tool Needed
```json
{
  "task": "What is 2 + 2?",
  "expected": {
    "tools_used": [],
    "result": "4"
  }
}
```

### Test 4: High-Cost Scenario (Monitor only)
```json
{
  "task": "Search the web for 100 different topics",
  "expected": {
    "tools_used": ["web_search"],
    "note": "May be expensive; ensure costs are recorded per call"
  }
}
```

## Quick Validation Script
```python
# test_tools.py
import requests
import json

def test_mcp_tools():
    base_url = "http://localhost:8000"
    
    # 1. Check tools available
    print("Checking available tools...")
    response = requests.get(f"{base_url}/tools")
    tools = response.json()["data"]["tools"]
    assert len(tools) >= 5, f"Expected 5+ tools, got {len(tools)}"
    
    # 2. Test calculator
    print("Testing calculator tool...")
    response = requests.post(
        f"{base_url}/execute",
        json={"task": "Calculate average of 10, 20, 30"}
    )
    result = response.json()
    assert result["success"]
    assert "calculator" in result["data"]["tools_used"]
    assert result["cost"]["total"] < 0.20  # GPT-4 family may be higher
    print(f"Calculator result: {result['data']['result']}")
    
    # 3. Test multi-tool
    print("Testing multi-tool execution...")
    response = requests.post(
        f"{base_url}/execute",
        json={"task": "Sum 1,2,3 then analyze the result"}
    )
    result = response.json()
    assert result["success"]
    assert len(result["data"]["tools_used"]) >= 2
    
    # 4. Check cost tracking
    print("Checking cost tracking...")
    response = requests.get(f"{base_url}/costs")
    costs = response.json()["data"]
    assert costs["today"] > 0
    print(f"Total cost today: ${costs['today']:.3f}")
    
    print("✅ All tests passed!")

if __name__ == "__main__":
    test_mcp_tools()
```

## Expected Performance
- Simple tool execution: <1s
- Multi-tool task: <3s
- Cost calculation: Instant
- Tool selection accuracy: >90%

## Cost Expectations
| Operation | Expected Cost | Max Acceptable |
|-----------|--------------|----------------|
| Simple math | $0.01-0.05 | $0.10 |
| Text summary | $0.05-0.20 | $0.40 |
| SQL query | $0.02-0.08 | $0.15 |
| Web search | $0.05-0.20 | $0.50 |
| Multi-tool | $0.10-0.40 | $0.75 |

## Debug Output Format
When debugging enabled:
```
=== TASK ANALYSIS ===
Task: Calculate average of numbers
Tools needed: ['calculator']
Reasoning: Mathematical operation requires calculator

=== TOOL EXECUTION ===
Tool: calculator
Input: {"numbers": [10, 20, 30], "operation": "average"}
Output: 20.0
Cost: $0.001
LLM tokens: 145

=== COST TRACKING ===
Operation cost: $0.012
Daily total: $2.45
```
```

## MCP Protocol Validation
```python
# Verify MCP compliance
def test_mcp_protocol():
    from src.mcp import server
    
    # Test tool registration
    tools = server.list_tools()
    for tool in tools:
        assert "name" in tool
        assert "description" in tool
        assert "parameters" in tool
        
    # Test tool execution format
    result = server.execute_tool(
        "calculator",
        {"numbers": [1, 2], "operation": "sum"}
    )
    assert "success" in result
    assert "result" in result
    assert "cost" in result
```