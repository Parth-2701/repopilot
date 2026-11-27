import json
import sqlite3
from contextlib import closing

from .config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS analysis_runs(
  id TEXT PRIMARY KEY, repository TEXT, objective TEXT, created_at TEXT,
  status TEXT, result_json TEXT);
CREATE INDEX IF NOT EXISTS idx_runs_created ON analysis_runs(created_at);
CREATE TABLE IF NOT EXISTS agent_steps(
  id INTEGER PRIMARY KEY, run_id TEXT REFERENCES analysis_runs(id), step_number INTEGER,
  agent_name TEXT, tool_name TEXT, input_summary TEXT, output_summary TEXT,
  status TEXT, duration_ms INTEGER);
CREATE INDEX IF NOT EXISTS idx_steps_run ON agent_steps(run_id);
"""


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(settings.database_path)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    return db


def save_run(r: dict) -> None:
    with closing(connect()) as db, db:  # inner "db" commits, closing() closes
        db.execute("INSERT INTO analysis_runs VALUES (?,?,?,?,?,?)",
                   (r["run_id"], r["repository"]["full_name"], r["objective"],
                    r["created_at"], r["status"], json.dumps(r, default=str)))
        db.executemany(
            "INSERT INTO agent_steps(run_id,step_number,agent_name,tool_name,input_summary,"
            "output_summary,status,duration_ms) VALUES (?,?,?,?,?,?,?,?)",
            [(r["run_id"], s["step_number"], s["agent_name"], s["tool_name"],
              s["input_summary"], s["output_summary"], s["status"], s["duration_ms"])
             for s in r["agent_trace"]])


def get_run(run_id: str) -> dict | None:
    with closing(connect()) as db:
        row = db.execute("SELECT result_json FROM analysis_runs WHERE id=?", (run_id,)).fetchone()
    return json.loads(row[0]) if row else None


def list_runs(limit: int = 20) -> list[dict]:
    with closing(connect()) as db:
        rows = db.execute("SELECT id,repository,objective,created_at,status FROM analysis_runs "
                          "ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    keys = ("run_id", "repository", "objective", "created_at", "status")
    return [dict(zip(keys, row)) for row in rows]
