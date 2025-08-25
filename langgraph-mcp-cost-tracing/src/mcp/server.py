from typing import Any, Dict
from .registry import registry

async def list_tools() -> Dict[str, Any]:
    return {'success': True, 'data': {'tools': registry.list_tools()}}

async def execute_tool(name: str, params: Dict[str, Any]) -> Dict[str, Any]:
    tool = registry.get(name)
    if not tool:
        return {'success': False, 'error': f'tool {name} not found'}
    try:
        result = await tool.execute(**params)
        return result if isinstance(result, dict) else {'success': True, 'result': result}
    except Exception as e:
        return {'success': False, 'error': str(e)}
