from typing import Any, Dict, List
import os
import requests
from src.tools.base import MCPTool

class WebSearchTool(MCPTool):
    name = 'web_search'
    description = 'Web search via SerpAPI'
    parameters_schema = {
        'query': 'string',
        'num': 'integer (default 5)'
    }
    cost_per_use = 0.010

    async def execute(self, **params) -> Dict[str, Any]:
        query: str = params.get('query', '')
        num: int = int(params.get('num', 5))
        if not query:
            return {'success': False, 'error': 'query is required', 'cost': self.cost_per_use}
        key = os.getenv('SERPAPI_API_KEY')
        if not key:
            return {'success': False, 'error': 'SERPAPI_API_KEY not set', 'cost': 0.0}
        url = 'https://serpapi.com/search.json'
        r = requests.get(url, params={'engine': 'google', 'q': query, 'api_key': key, 'num': num})
        r.raise_for_status()
        data = r.json()
        results: List[Dict[str, Any]] = []
        for item in (data.get('organic_results') or [])[:num]:
            results.append({
                'title': item.get('title'),
                'link': item.get('link'),
                'snippet': item.get('snippet'),
            })
        return {'success': True, 'result': results, 'cost': self.cost_per_use}
