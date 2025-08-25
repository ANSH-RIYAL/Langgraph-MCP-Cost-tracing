class Config:
    # Model pricing (per 1k tokens)
    GPT4_INPUT_COST = 0.010
    GPT4_OUTPUT_COST = 0.030

    # Tool costs (flat per use, excluding LLM tokens where applicable)
    TOOL_COSTS = {
        'calculator': 0.001,
        'summarizer': 0.005,
        'sql_query': 0.002,
        'web_search': 0.010,
        'analyzer': 0.003
    }

