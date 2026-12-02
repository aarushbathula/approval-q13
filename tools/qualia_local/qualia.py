"""Local stand-in for the Qualia client, for running the scripts in this repository.

It implements the subset of the API that the scripts use:
  await add_evidence(kind, description=..., **fields)  -> appends a JSON line to results/evidence.jsonl
  table(name, title=None, replace_own=False)           -> a table handle
  await table.write(rows, row_ids=None)                 -> saves results/tables/<name>.json (rows are appended)
  await table.read()                                    -> loads results/tables/<name>.json, or raises
                                                          LocalStoreError if the table exists only in the
                                                          private Qualia store.

Output goes to $QUALIA_LOCAL_DIR (default: ./results). Nothing is sent anywhere.
Use it with:  PYTHONPATH=tools/qualia_local python <script>
"""
import asyncio
import json
import os
import re
import time
from pathlib import Path

__all__ = ["add_evidence", "table", "LocalStoreError"]


class LocalStoreError(RuntimeError):
    """Raised when a table is read locally but was only written to the private Qualia store."""


def _root() -> Path:
    root = Path(os.environ.get("QUALIA_LOCAL_DIR", "results"))
    root.mkdir(parents=True, exist_ok=True)
    return root


def _safe(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_") or "table"


async def add_evidence(kind, description=None, **fields):
    rec = {"kind": kind, "description": description, "time": time.time(), **fields}
    path = _root() / "evidence.jsonl"
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")
    return {"ok": True, "store": "local", "kind": kind, "file": str(path)}


class _Table:
    def __init__(self, name, title=None, replace_own=False):
        self.name = name
        self.title = title
        self.replace_own = replace_own
        self._reset_done = False
        self.path = _root() / "tables" / f"{_safe(name)}.json"

    def _load(self):
        if self.path.exists():
            return json.loads(self.path.read_text(encoding="utf-8"))
        return {"name": self.name, "title": self.title, "rows": [], "row_ids": []}

    async def write(self, rows, row_ids=None):
        if isinstance(rows, str):                      # text payload: store as a single record
            rows = [{"text": rows}]
        if isinstance(rows, dict):
            rows = [rows]
        data = self._load()
        if self.replace_own and not self._reset_done:  # first write in this process replaces old rows
            data = {"name": self.name, "title": self.title, "rows": [], "row_ids": []}
        self._reset_done = True
        ids = list(row_ids) if row_ids is not None else [None] * len(rows)
        data["rows"].extend(rows)
        data["row_ids"].extend(ids)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(data, indent=1, default=str), encoding="utf-8")
        return {"ok": True, "store": "local", "table": self.name, "added": len(rows),
                "total": len(data["rows"]), "file": str(self.path)}

    async def read(self):
        if not self.path.exists():
            raise LocalStoreError(
                f"Table '{self.name}' is not in the local results folder. Its data was written to the "
                f"private Qualia store, which this repository does not include. Re-run the writing "
                f"script locally to recreate it, or ask the owner for the stored table.")
        return json.loads(self.path.read_text(encoding="utf-8"))


def table(name, title=None, replace_own=False):
    return _Table(name, title=title, replace_own=replace_own)
