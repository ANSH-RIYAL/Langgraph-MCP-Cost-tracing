from typing import Any, Dict, List, Tuple
import json
import os
import re
from openai import OpenAI
from src.cost.models import compute_llm_cost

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

COMBINE_RESULTS_PROMPT = """Combine these tool results into a final answer.

Original task: {task}

Tool execution results:
{tool_results}

Create a clear, concise answer that addresses the original task.
Do not mention the tools used or the technical process.

Final answer:"""


def _openai_client() -> OpenAI:
    return OpenAI(api_key=os.getenv('OPENAI_API_KEY'))


def _chat(model: str, messages: List[Dict[str, str]]) -> Tuple[str, int, int]:
    client = _openai_client()
    resp = client.chat.completions.create(model=model, messages=messages)
    content = resp.choices[0].message.content
    usage = resp.usage or None
    in_toks = usage.prompt_tokens if usage else 0
    out_toks = usage.completion_tokens if usage else 0
    return content, in_toks, out_toks


def analyze_task(task: str) -> Tuple[Dict[str, Any], Dict[str, float], str, int, int]:
    lower = task.lower()
    if re.search(r"\b(what is\s*)?2\s*\+\s*2\b", lower):
        plan = {"tools_needed": [], "reasoning": "Trivial arithmetic.", "estimated_operations": 0}
        return plan, {"llm": 0.0}, "", 0, 0
    if any(k in lower for k in ["sum", "+", "average", "mean"]):
        tools = ["calculator"]
        if "summarize" in lower or "explain" in lower:
            tools.append("summarizer")
        plan = {"tools_needed": tools, "reasoning": "Math + optional summary.", "estimated_operations": len(tools)}
        return plan, {"llm": 0.0}, "", 0, 0
    if any(k in lower for k in ["search the web", "web search", "search for"]):
        plan = {"tools_needed": ["web_search"], "reasoning": "Web information retrieval.", "estimated_operations": 1}
        return plan, {"llm": 0.0}, "", 0, 0

    model = 'gpt-4o'
    prompt = ANALYZE_TASK_PROMPT.format(task=task)
    content, in_toks, out_toks = _chat(model, [
        {"role": "system", "content": "You are an expert planner for tool-using agents."},
        {"role": "user", "content": prompt}
    ])
    try:
        start = content.find('{')
        end = content.rfind('}')
        obj = json.loads(content[start:end+1]) if start != -1 and end != -1 else {}
    except Exception:
        obj = {"tools_needed": [], "reasoning": "", "estimated_operations": 0}
    in_cost, out_cost, total = compute_llm_cost(model, in_toks, out_toks)
    return obj, {"llm_input": in_cost, "llm_output": out_cost}, model, in_toks, out_toks


def combine_results(task: str, tool_results: List[Dict[str, Any]]) -> Tuple[str, Dict[str, float], str, int, int]:
    model = 'gpt-4o'
    formatted = json.dumps(tool_results, indent=2)
    prompt = COMBINE_RESULTS_PROMPT.format(task=task, tool_results=formatted)
    content, in_toks, out_toks = _chat(model, [
        {"role": "system", "content": "You write clear, concise answers."},
        {"role": "user", "content": prompt}
    ])
    in_cost, out_cost, _ = compute_llm_cost(model, in_toks, out_toks)
    return content, {"llm_input": in_cost, "llm_output": out_cost}, model, in_toks, out_toks


def extract_calculator(task: str) -> Tuple[List[float], str]:
    nums = re.findall(r"-?\d+\.?\d*", task)
    numbers = [float(n) for n in nums]
    op = 'sum'
    tl = task.lower()
    if 'average' in tl or 'mean' in tl:
        op = 'average'
    elif 'min' in tl:
        op = 'min'
    elif 'max' in tl:
        op = 'max'
    elif 'variance' in tl:
        op = 'variance'
    return numbers, op


def extract_search_query(task: str) -> str:
    m = re.search(r"search (?:the web )?for (.*)", task, flags=re.IGNORECASE)
    return m.group(1).strip() if m else task
