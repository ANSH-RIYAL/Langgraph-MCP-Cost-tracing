from typing import Any, Dict

class MCPTool:
    name: str = ''
    description: str = ''
    parameters_schema: Dict[str, Any] = {}
    cost_per_use: float = 0.0

    async def execute(self, **params) -> Dict[str, Any]:
        return {
            'success': True,
            'result': None,
            'cost': self.cost_per_use
        }
