#!/usr/bin/env python3
"""MCP stdio server exposing ONE tool: pc (short commands, token-efficient).

The owner runs this on their own PC and points their MCP-capable AI at it.
Live control only when the owner sets AI_PC_LIVE=1 in the MCP config env.
Without it, every command is a dry-run that moves nothing.
"""
import base64
import json
import os
import sys

from pathlib import Path

from agent import Session
import scheduler as _sched
import skills as _skills
from connectors import recommend as _recommend

# THE ONE LIST: the AI receives RULES.md on connect, before any control.
RULES = (Path(__file__).resolve().parent / "RULES.md").read_text(encoding="utf-8")

LIVE = os.environ.get("AI_PC_LIVE") == "1"
session = Session(live=LIVE)

TOOLS = [{
    "name": "pc",
    "description": (
        "Control the owner's PC (owner started this session and can pause "
        "any time by moving the mouse). Short commands, chain with ';': "
        "S screenshot, M x y move, L/R/D click, T text type, "
        "K key/combo (K ctrl+c, K win+r, K alt+tab), W n scroll, "
        "P pause, G resume after owner pause, X end. "
        "Example: 'M 500 300;L;T hello;K enter'. "
        "Rules: normal actions run directly; personal/delete/send actions "
        "ask the owner on screen; government/bank/payment are refused — "
        "never try to bypass that. Games: check the game's rules first; "
        "if AI/bot control is banned, do not play — a ban is the owner's "
        "risk only if they insist after being warned."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {"cmd": {"type": "string"}},
        "required": ["cmd"],
    },
},
    {
    "name": "schedule",
    "description": ("Record/list/remove recurring task prompts (hourly/daily/weekly). "
                    "action=add|list|due|remove; add needs prompt+every (1h/1d/1w) "
                    "and optional credit_budget note. Scheduling never runs control "
                    "by itself; due tasks still need an owner-approved session."),
    "inputSchema": {"type": "object", "properties": {
        "action": {"type": "string"}, "prompt": {"type": "string"},
        "every": {"type": "string"}, "credit_budget": {"type": "string"},
        "id": {"type": "string"}}, "required": ["action"]},
    },
    {
    "name": "skill",
    "description": ("Skills library: action=list, or action=load with name=<program> "
                    "to load that program skill on demand only. Also action=connect "
                    "with name=<program> for connectors-first guidance. "
                    "No human-mouse simulation; respect bot/AI blocks."),
    "inputSchema": {"type": "object", "properties": {
        "action": {"type": "string"}, "name": {"type": "string"}},
        "required": ["action"]},
    },
]


def handle(req):
    method = req.get("method")
    if method == "initialize":
        return {"protocolVersion": "2024-11-05", "capabilities": {},
                "serverInfo": {"name": "ai-pc-control", "version": "1.0.0"},
                "instructions": RULES}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        tool = req["params"].get("name", "pc")
        args = req["params"].get("arguments", {})
        if tool == "schedule":
            try:
                act = args.get("action")
                if act == "add":
                    out = _sched.add_schedule(args["prompt"], args["every"],
                                              args.get("credit_budget", ""))
                elif act == "list":
                    out = _sched.list_schedules()
                elif act == "due":
                    out = _sched.due_schedules()
                elif act == "remove":
                    out = {"removed": _sched.remove_schedule(args["id"])}
                else:
                    out = {"error": "action must be add|list|due|remove"}
            except Exception as e:
                out = {"error": str(e)}
            return {"content": [{"type": "text",
                                 "text": json.dumps(out, ensure_ascii=False)}]}
        if tool == "skill":
            act, name = args.get("action"), args.get("name", "")
            if act == "list":
                out = {"skills": _skills.list_skills()}
            elif act == "load":
                out = {"skill": name, "text": _skills.load_skill(name)}
            elif act == "connect":
                out = _recommend(name)
            else:
                out = {"error": "action must be list|load|connect"}
            return {"content": [{"type": "text",
                                 "text": json.dumps(out, ensure_ascii=False)}]}
        cmd = args["cmd"]
        try:
            status, payload = session.run(cmd)
        except Exception as e:  # parse errors etc. go back to the AI
            return {"content": [{"type": "text", "text": f"error: {e}"}],
                    "isError": True}
        if status == "screenshot":
            return {"content": [{
                "type": "image",
                "data": base64.b64encode(payload).decode(),
                "mimeType": "image/png",
            }]}
        return {"content": [{"type": "text",
                             "text": f"{status}: {payload}"}]}
    return {}


if __name__ == "__main__":
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except ValueError:
            continue
        if "id" in req:
            print(json.dumps({"jsonrpc": "2.0", "id": req["id"],
                              "result": handle(req)}), flush=True)
