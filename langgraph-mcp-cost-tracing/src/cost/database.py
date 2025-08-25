import sqlite3
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

DB_PATH = Path('data/costs.db')

SCHEMA_OPS = (
    """
CREATE TABLE IF NOT EXISTS operations (
  id INTEGER PRIMARY KEY,
  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
  task TEXT,
  tools_used TEXT,
  total_cost REAL,
  cost_breakdown TEXT,
  model TEXT,
  input_tokens INTEGER,
  output_tokens INTEGER,
  execution_time_ms INTEGER
);
"""
)

SCHEMA_DAILY = (
    """
CREATE TABLE IF NOT EXISTS daily_costs (
  date DATE PRIMARY KEY,
  total_cost REAL,
  operation_count INTEGER
);
"""
)


def get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute(SCHEMA_OPS)
    conn.execute(SCHEMA_DAILY)
    conn.commit()
    return conn


def insert_operation(
    conn: sqlite3.Connection,
    task: str,
    tools: List[str],
    total_cost: float,
    breakdown: Dict[str, float],
    model: str = "",
    input_tokens: int = 0,
    output_tokens: int = 0,
    exec_ms: int = 0,
) -> None:
    conn.execute(
        """
        INSERT INTO operations (
            task, tools_used, total_cost, cost_breakdown, model, input_tokens, output_tokens, execution_time_ms
        ) VALUES (?,?,?,?,?,?,?,?)
        """,
        (
            task,
            json.dumps(tools),
            total_cost,
            json.dumps(breakdown),
            model,
            input_tokens,
            output_tokens,
            exec_ms,
        ),
    )
    conn.commit()


def summary(conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.cursor()
    cur.execute("SELECT COALESCE(SUM(total_cost),0) FROM operations WHERE DATE(timestamp)=DATE('now')")
    today = float(cur.fetchone()[0] or 0.0)
    cur.execute("SELECT COALESCE(SUM(total_cost),0) FROM operations WHERE DATE(timestamp)>=DATE('now','-7 day')")
    week = float(cur.fetchone()[0] or 0.0)
    cur.execute("SELECT COALESCE(SUM(total_cost),0) FROM operations WHERE strftime('%Y-%m', timestamp)=strftime('%Y-%m','now')")
    month = float(cur.fetchone()[0] or 0.0)
    cur.execute(
        """
        SELECT timestamp, task, tools_used, model, input_tokens, output_tokens, total_cost
        FROM operations
        ORDER BY timestamp DESC
        LIMIT 10
        """
    )
    ops: List[Dict[str, Any]] = []
    for r in cur.fetchall():
        ops.append(
            {
                "timestamp": r[0],
                "task": r[1],
                "tools": json.loads(r[2] or "[]"),
                "model": r[3] or "",
                "input_tokens": int(r[4] or 0),
                "output_tokens": int(r[5] or 0),
                "cost": float(r[6] or 0.0),
            }
        )
    return {"today": today, "week": week, "month": month, "recent_operations": ops}
