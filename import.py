#!/usr/bin/env python3
"""Import the uptime workflow into the self-hosted n8n and prove the API works.

Key lives in ~/.hermes/.creds/n8n.env as N8N_API_KEY=... (0600, never in chat).

    import.py            import + list
    import.py --test     also activate it and show the last executions
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
CRED = Path.home() / ".hermes" / ".creds" / "n8n.env"
BASE = os.environ.get("N8N_BASE", "http://192.168.1.116:5678/api/v1")


def key() -> str:
    if not CRED.is_file():
        sys.exit(f"missing {CRED} — write N8N_API_KEY=... into it (chmod 600)")
    for line in CRED.read_text().splitlines():
        if line.strip().startswith("N8N_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit(f"{CRED} has no N8N_API_KEY= line")


def call(path: str, method: str = "GET", body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f"{BASE}{path}", data=data, method=method,
                                 headers={"X-N8N-API-KEY": key(),
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {path} -> {e.code}: {e.read()[:300].decode(errors='replace')}")


def main() -> None:
    wf = json.loads((HERE / "uptime-telegram-alert.json").read_text())
    existing = call("/workflows").get("data", [])
    print(f"api ok — {len(existing)} workflow(s) on the instance")
    for w in existing:
        print(f"  {w['id']}  {w['name']}  active={w.get('active')}")

    if any(w["name"] == wf["name"] for w in existing):
        print(f"'{wf['name']}' already imported — not duplicating")
        return

    payload = {"name": wf["name"], "nodes": wf["nodes"],
               "connections": wf["connections"], "settings": wf.get("settings", {})}
    new = call("/workflows", "POST", payload)
    print(f"imported id={new.get('id')} name={new.get('name')}")
    print(f"activate: POST /workflows/{new.get('id')}/activate")
    if "--test" in sys.argv:
        act = call(f"/workflows/{new['id']}/activate", "POST")
        print("active now:", act.get("active"))


if __name__ == "__main__":
    main()
