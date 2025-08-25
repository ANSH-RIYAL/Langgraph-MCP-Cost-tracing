from typing import Tuple
from src.config import Config

# Returns (input_cost, output_cost, total_cost) given tokens and model family

def compute_llm_cost(model: str, prompt_tokens: int, completion_tokens: int) -> Tuple[float, float, float]:
    # Simple mapping: treat all GPT-4 family with same pricing placeholders
    in_cost = (prompt_tokens / 1000.0) * Config.GPT4_INPUT_COST
    out_cost = (completion_tokens / 1000.0) * Config.GPT4_OUTPUT_COST
    return in_cost, out_cost, in_cost + out_cost
