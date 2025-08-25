from typing import Any, Dict
import os
from openai import OpenAI
from src.tools.base import MCPTool
from src.cost.models import compute_llm_cost

SYSTEM = "You are a concise assistant. Summarize the input clearly."

class SummarizerTool(MCPTool):
    name = 'summarizer'
    description = 'Summarize long text'
    parameters_schema = {
        'text': 'string',
        'max_length': 'integer'
    }
    cost_per_use = 0.005  # base tool overhead cost

    async def execute(self, **params) -> Dict[str, Any]:
        text = params.get('text')
        max_length = params.get('max_length', 120)
        if not text or not isinstance(text, str):
            return {'success': False, 'error': 'text is required', 'cost': self.cost_per_use}
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            return {'success': False, 'error': 'OPENAI_API_KEY not set', 'cost': 0.0}
        try:
            client = OpenAI(api_key=api_key)
            model = 'gpt-4o'
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": f"Summarize in <= {max_length} words: {text}"},
                ],
                temperature=0.2,
            )
            content = resp.choices[0].message.content or ""
            usage = getattr(resp, 'usage', None)
            in_toks = getattr(usage, 'prompt_tokens', 0) if usage else 0
            out_toks = getattr(usage, 'completion_tokens', 0) if usage else 0
            in_cost, out_cost, llm_cost = compute_llm_cost(model, in_toks, out_toks)
            total_cost = self.cost_per_use + llm_cost
            return {
                'success': True,
                'result': content,
                'cost': total_cost,
                'meta': {
                    'model': model,
                    'input_tokens': in_toks,
                    'output_tokens': out_toks,
                    'llm_cost': llm_cost,
                    'tool_overhead': self.cost_per_use,
                    'breakdown': {
                        'summarizer': self.cost_per_use,
                        'llm_input': in_cost,
                        'llm_output': out_cost,
                    }
                }
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'result': '',
                'cost': 0.0,
                'meta': {
                    'model': '',
                    'input_tokens': 0,
                    'output_tokens': 0,
                    'llm_cost': 0.0,
                    'tool_overhead': 0.0,
                    'breakdown': {}
                }
            }
