from typing import Any, Dict, List
from .base import MCPTool

class CalculatorTool(MCPTool):
    name = 'calculator'
    description = 'Perform mathematical operations'
    parameters_schema = {
        'numbers': 'array of numbers',
        'operation': 'sum|average|min|max|variance'
    }
    cost_per_use = 0.001

    async def execute(self, **params) -> Dict[str, Any]:
        numbers: List[float] = params.get('numbers', [])
        op: str = params.get('operation', 'sum')
        if not isinstance(numbers, list) or not numbers:
            return {'success': False, 'error': 'numbers must be a non-empty list', 'cost': self.cost_per_use}
        if op == 'sum':
            result = sum(numbers)
        elif op == 'average':
            result = sum(numbers) / len(numbers)
        elif op == 'min':
            result = min(numbers)
        elif op == 'max':
            result = max(numbers)
        elif op == 'variance':
            mean = sum(numbers) / len(numbers)
            result = sum((x-mean)**2 for x in numbers) / len(numbers)
        else:
            return {'success': False, 'error': 'unsupported operation', 'cost': self.cost_per_use}
        return {'success': True, 'result': result, 'cost': self.cost_per_use}
