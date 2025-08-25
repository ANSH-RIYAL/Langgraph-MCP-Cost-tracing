from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Dict, List
import time
import os
from dotenv import load_dotenv

from src.mcp import server
from src.cost.tracker import CostTracker
from src.mcp.registry import registry
from src.agent.tool_selector import analyze_task, combine_results, extract_calculator, extract_search_query

load_dotenv()

app = FastAPI()
cost_tracker = CostTracker()

class ExecuteRequest(BaseModel):
    task: str
    max_cost: float | None = None

@app.get("/tools")
async def get_tools():
    return await server.list_tools()

@app.get("/costs")
def get_costs():
    data = cost_tracker.summarize()
    return {"success": True, "data": data}

@app.post("/execute")
async def execute(req: ExecuteRequest):
    task = req.task
    start = time.time()
    used_tools: List[str] = []
    breakdown: Dict[str, float] = {}
    total_cost = 0.0
    model = ""
    input_tokens = 0
    output_tokens = 0

    # Analyze
    plan, llm_bd, plan_model, plan_in, plan_out = analyze_task(task)
    if llm_bd.get("llm_input", 0) or llm_bd.get("llm_output", 0):
        breakdown.update(llm_bd)
        total_cost += sum(llm_bd.values())
        model = plan_model
        input_tokens += plan_in
        output_tokens += plan_out

    execution_path = []
    result_for_summary: List[Dict[str, Any]] = []
    tools_needed = plan.get("tools_needed", [])

    # Execute
    for tool_name in tools_needed:
        if tool_name == 'calculator':
            numbers, op = extract_calculator(task)
            res = await server.execute_tool('calculator', {"numbers": numbers, "operation": op})
            used_tools.append('calculator')
            cost = registry.get('calculator').cost_per_use
            breakdown['calculator'] = breakdown.get('calculator', 0) + cost
            total_cost += cost
            execution_path.append({"tool": "calculator", "input": {"numbers": numbers, "operation": op}, "output": res.get('result'), "cost": cost})
            result_for_summary.append({"calculator": res.get('result')})
        elif tool_name == 'web_search':
            q = extract_search_query(task)
            res = await server.execute_tool('web_search', {"query": q, "num": 5})
            used_tools.append('web_search')
            cost = registry.get('web_search').cost_per_use
            breakdown['web_search'] = breakdown.get('web_search', 0) + cost
            total_cost += cost
            execution_path.append({"tool": "web_search", "input": {"query": q}, "output": res.get('result'), "cost": cost})
            result_for_summary.append({"web_search": res.get('result')})
        elif tool_name == 'analyzer':
            numbers, _ = extract_calculator(task)
            res = await server.execute_tool('analyzer', {"values": numbers})
            used_tools.append('analyzer')
            cost = registry.get('analyzer').cost_per_use
            breakdown['analyzer'] = breakdown.get('analyzer', 0) + cost
            total_cost += cost
            execution_path.append({"tool": "analyzer", "input": {"values": numbers}, "output": res.get('result'), "cost": cost})
            result_for_summary.append({"analyzer": res.get('result')})
        elif tool_name == 'sql_query':
            execution_path.append({"tool": "sql_query", "input": {}, "output": "not configured", "cost": 0})
        elif tool_name == 'summarizer':
            text = f"Task: {task}\nTool results: {result_for_summary}"
            res = await server.execute_tool('summarizer', {"text": text, "max_length": 120})
            used_tools.append('summarizer')
            meta = res.get('meta') or {}
            if 'breakdown' in meta:
                for k, v in meta['breakdown'].items():
                    breakdown[k] = breakdown.get(k, 0.0) + float(v)
            if 'llm_cost' in meta:
                total_cost += float(meta['llm_cost'])
            model = meta.get('model', model)
            input_tokens += int(meta.get('input_tokens', 0))
            output_tokens += int(meta.get('output_tokens', 0))
            execution_path.append({"tool": "summarizer", "input": {"text": "..."}, "output": res.get('result'), "cost": meta.get('llm_cost', 0.0) + meta.get('breakdown', {}).get('summarizer', 0.0)})
            final_answer = res.get('result')
            exec_ms = int((time.time() - start) * 1000)
            cost_tracker.record(task=task, tools=used_tools, total_cost=total_cost, breakdown=breakdown, model=model, input_tokens=input_tokens, output_tokens=output_tokens, exec_ms=exec_ms)
            return {"success": True, "data": {"result": final_answer, "tools_used": used_tools, "execution_path": execution_path}, "cost": {"total": total_cost, "breakdown": breakdown}}

    # Summarize (combine) if needed
    final_answer = None
    if result_for_summary:
        final_answer, comb_bd, comb_model, comb_in, comb_out = combine_results(task, result_for_summary)
        for k, v in comb_bd.items():
            breakdown[k] = breakdown.get(k, 0.0) + float(v)
        total_cost += sum(comb_bd.values())
        model = comb_model
        input_tokens += comb_in
        output_tokens += comb_out

    exec_ms = int((time.time() - start) * 1000)
    cost_tracker.record(task=task, tools=used_tools, total_cost=total_cost, breakdown=breakdown, model=model, input_tokens=input_tokens, output_tokens=output_tokens, exec_ms=exec_ms)
    return {"success": True, "data": {"result": final_answer if final_answer is not None else result_for_summary or "" , "tools_used": used_tools, "execution_path": execution_path}, "cost": {"total": total_cost, "breakdown": breakdown}}
