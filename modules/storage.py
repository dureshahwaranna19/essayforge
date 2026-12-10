import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
import streamlit as st

DB_PATH = Path("essayforge.db")

class Store:
    """Small storage adapter: Supabase when configured; local SQLite otherwise.

    Supabase uses one private JSONB table named app_records. For personal use,
    enable RLS and use a private deployment/password. Never expose service keys.
    """
    def __init__(self):
        self.supabase = None
        try:
            url = st.secrets.get("SUPABASE_URL", "")
            key = st.secrets.get("SUPABASE_KEY", "")
            if url and key:
                from supabase import create_client
                self.supabase = create_client(url, key)
        except Exception:
            self.supabase = None
        if self.supabase is None:
            self._init_sqlite()

    def _connect(self):
        con = sqlite3.connect(DB_PATH)
        con.row_factory = sqlite3.Row
        return con

    def _init_sqlite(self):
        with self._connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_type TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL
            )""")

    def add(self, record_type, payload):
        stamp = datetime.now(timezone.utc).isoformat()
        row = {"record_type": record_type, "payload": payload, "created_at": stamp}
        if self.supabase:
            result = self.supabase.table("app_records").insert(row).execute()
            return result.data[0] if result.data else row
        with self._connect() as con:
            cur = con.execute(
                "INSERT INTO records(record_type,payload,created_at) VALUES(?,?,?)",
                (record_type, json.dumps(payload, ensure_ascii=False), stamp)
            )
            return {"id": cur.lastrowid, **row}

    def list(self, record_type=None, limit=500):
        if self.supabase:
            q = self.supabase.table("app_records").select("*").order("created_at", desc=True).limit(limit)
            if record_type:
                q = q.eq("record_type", record_type)
            result = q.execute()
            return result.data or []
        with self._connect() as con:
            if record_type:
                rows = con.execute(
                    "SELECT * FROM records WHERE record_type=? ORDER BY id DESC LIMIT ?",
                    (record_type, limit)
                ).fetchall()
            else:
                rows = con.execute("SELECT * FROM records ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        output = []
        for r in rows:
            output.append({
                "id": r["id"], "record_type": r["record_type"],
                "payload": json.loads(r["payload"]), "created_at": r["created_at"]
            })
        return output

    def delete(self, record_id):
        if self.supabase:
            self.supabase.table("app_records").delete().eq("id", record_id).execute()
        else:
            with self._connect() as con:
                con.execute("DELETE FROM records WHERE id=?", (record_id,))
