from typing import Dict
from src.tools.calculator import CalculatorTool
from src.tools.summarizer import SummarizerTool
from src.tools.sql_query import SQLQueryTool
from src.tools.web_search import WebSearchTool
from src.tools.analyzer import AnalyzerTool

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, object] = {}
        self.register(CalculatorTool())
        self.register(SummarizerTool())
        self.register(SQLQueryTool())
        self.register(WebSearchTool())
        self.register(AnalyzerTool())

    def register(self, tool) -> None:
        self._tools[tool.name] = tool

    def list_tools(self):
        tools = []
        for t in self._tools.values():
            tools.append({
                'name': t.name,
                'description': getattr(t, 'description', ''),
                'cost_per_use': getattr(t, 'cost_per_use', 0.0),
                'parameters': getattr(t, 'parameters_schema', {}),
            })
        return tools

    def get(self, name: str):
        return self._tools.get(name)

registry = ToolRegistry()
