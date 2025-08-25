from typing import Any, Dict, List
from statistics import mean, median, pstdev, pvariance
from src.tools.base import MCPTool

class AnalyzerTool(MCPTool):
    name = 'analyzer'
    description = 'Basic statistics on datasets'
    parameters_schema = {
        'values': 'array of numbers'
    }
    cost_per_use = 0.003

    async def execute(self, **params) -> Dict[str, Any]:
        values: List[float] = params.get('values', [])
        if not isinstance(values, list) or not values:
            return {'success': False, 'error': 'values must be a non-empty list', 'cost': self.cost_per_use}
        result = {
            'count': len(values),
            'mean': mean(values),
            'median': median(values),
            'min': min(values),
            'max': max(values),
            'variance': pvariance(values),
            'stdev': pstdev(values),
        }
        return {'success': True, 'result': result, 'cost': self.cost_per_use}
