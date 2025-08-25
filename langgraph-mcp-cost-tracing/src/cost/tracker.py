import time
from typing import Any, Dict, List
from .database import get_conn, insert_operation, summary

class CostTracker:
    def __init__(self):
        self.conn = get_conn()

    def record(
        self,
        task: str,
        tools: List[str],
        total_cost: float,
        breakdown: Dict[str, float],
        model: str = "",
        input_tokens: int = 0,
        output_tokens: int = 0,
        exec_ms: int = 0,
    ) -> None:
        insert_operation(
            self.conn,
            task=task,
            tools=tools,
            total_cost=total_cost,
            breakdown=breakdown,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            exec_ms=exec_ms,
        )

    def summarize(self) -> Dict[str, Any]:
        return summary(self.conn)
