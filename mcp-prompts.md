# PROMPTS - LangGraph MCP Tools with Cost Tracking

## Task Analysis Prompt
```python
ANALYZE_TASK_PROMPT = """Analyze this task and determine which tools to use.

Task: {task}

Available tools:
- calculator: Math operations (sum, average, min, max, variance)
- summarizer: Condense long text
- sql_query: Query databases (read-only)
- web_search: Get current information
- analyzer: Statistical analysis of data

Rules:
1. Use the minimum number of tools needed
2. Consider the order of tool execution
3. Prefer correctness and clarity; note costs for monitoring (no blocking)

Output format:
{
  "tools_needed": ["tool1", "tool2"],
  "reasoning": "Brief explanation",
  "estimated_operations": 3
}

Analysis:"""
```

## Tool Selection Prompt
```python
TOOL_SELECTION_PROMPT = """Select the best tool for this specific step.

Current task: {task}
Step needed: {step}
Previous results: {previous_results}

Available tools with costs:
- calculator ($0.001): Math operations
- summarizer ($0.005): Text summarization
- sql_query ($0.002): Database queries
- web_search ($0.010): Current information
- analyzer ($0.003): Data statistics

Choose ONE tool and explain why:
{
  "tool": "tool_name",
  "reason": "why this tool",
  "parameters": {...},
  "model_policy": "Use GPT‑4 family; pick smallest adequate model for the step"
}

Selection:"""
```

## Result Combination Prompt
```python
COMBINE_RESULTS_PROMPT = """Combine these tool results into a final answer.

Original task: {task}

Tool execution results:
{tool_results}

Create a clear, concise answer that addresses the original task.
Do not mention the tools used or the technical process.

Final answer:"""
```

## Calculator Tool Prompt
```python
CALCULATOR_PROMPT = """Extract the numbers and operation from this request.

Request: {request}

Identify:
- The numbers to operate on
- The operation (sum, average, min, max, variance)

Format:
{
  "numbers": [list],
  "operation": "operation_name"
}

Extraction:"""
```

## SQL Query Generation Prompt
```python
SQL_PROMPT = """Generate a READ-ONLY SQL query for this request.

Request: {request}
Available tables: {schema}

Rules:
1. ONLY SELECT statements allowed
2. No modifications (INSERT, UPDATE, DELETE)
3. Limit results to 100 rows

Query:"""
```

## Cost Summary Prompt
```python
COST_SUMMARY_PROMPT = """Summarize operation costs for monitoring.

Estimated operation cost: ${estimated_cost}
Tools planned: {tools_list}
Model: {model}
Token usage: input={input_tokens}, output={output_tokens}

Produce a brief, human-readable summary of costs and drivers.
Summary:"""
```