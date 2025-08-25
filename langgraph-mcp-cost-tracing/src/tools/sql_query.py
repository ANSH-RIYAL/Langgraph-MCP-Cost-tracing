from typing import Any, Dict
import sqlite3
from src.tools.base import MCPTool

class SQLQueryTool(MCPTool):
    name = 'sql_query'
    description = 'Execute read-only SQL queries against SQLite'
    parameters_schema = {
        'database': 'string path to sqlite db',
        'query': 'string (SELECT only, limited)'
    }
    cost_per_use = 0.002

    async def execute(self, **params) -> Dict[str, Any]:
        db = params.get('database')
        query = params.get('query')
        if not db or not query:
            return {'success': False, 'error': 'database and query are required', 'cost': self.cost_per_use}
        ql = query.strip().lower()
        if not ql.startswith('select') or (';' in ql and not ql.endswith(';')):
            return {'success': False, 'error': 'only single SELECT statements allowed', 'cost': self.cost_per_use}
        if any(x in ql for x in ['insert', 'update', 'delete', 'drop', 'alter']):
            return {'success': False, 'error': 'mutating statements are not allowed', 'cost': self.cost_per_use}
        # enforce limit
        if 'limit' not in ql:
            query = query.rstrip(';') + ' LIMIT 100;'
        conn = sqlite3.connect(db)
        cur = conn.cursor()
        cur.execute(query)
        cols = [c[0] for c in cur.description]
        rows = cur.fetchall()
        conn.close()
        result = [dict(zip(cols, r)) for r in rows]
        return {'success': True, 'result': result, 'cost': self.cost_per_use}
