#!/usr/bin/env python3
"""Scheduling for AI PC Control v1.2.

A schedule stores a task prompt to re-run every hour/day/week (or a custom
interval), plus an owner-set credit budget note. This module only RECORDS
and REPORTS due tasks; it never moves the mouse by itself and never bypasses
approval categories. When a task is due, the owner's AI/host starts a normal
owner-approved session and runs the prompt under RULES.md. Ask-category
actions still fail closed if the owner is not there to approve, and
government/bank/payment stays refused. No unattended live control.
"""
import json, re, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
STORE = HERE / "schedules.json"

UNITS = {"m": "minutes", "h": "hours", "d": "days", "w": "weeks"}
ALIASES = {"hourly": "1h", "daily": "1d", "weekly": "1w",
           "every hour": "1h", "every day": "1d", "every week": "1w",
           "كل ساعة": "1h", "كل يوم": "1d", "كل أسبوع": "1w", "اسبوعيا": "1w"}

def parse_interval(text):
    """'1h' '30m' '7d' '1w' 'hourly' 'weekly' 'كل ساعة' -> timedelta."""
    t = str(text).strip().lower()
    t = ALIASES.get(t, t)
    m = re.fullmatch(r"(\d+)\s*([mhdw])", t)
    if not m or int(m.group(1)) <= 0:
        raise ValueError(f"bad interval: {text!r} (use 30m, 1h, 1d, 1w, hourly, weekly)")
    return timedelta(**{UNITS[m.group(2)]: int(m.group(1))})

def _load(store=STORE):
    try:
        data = json.loads(Path(store).read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []

def _save(items, store=STORE):
    Path(store).write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

def add_schedule(prompt, every, credit_budget="", now=None, store=STORE):
    """credit_budget: owner's expected-credit note, e.g. 'max ~5000 tokens/run'.
    It is a note for the AI/host to respect and stop at, not a payment method."""
    if not str(prompt).strip():
        raise ValueError("empty prompt")
    interval = parse_interval(every)
    now = now or datetime.now(timezone.utc)
    item = {"id": uuid.uuid4().hex[:8], "prompt": str(prompt).strip(),
            "every": str(every), "interval_seconds": interval.total_seconds(),
            "credit_budget": str(credit_budget or ""),
            "enabled": True, "created_at": now.isoformat(),
            "last_run": None, "next_run": (now + interval).isoformat()}
    items = _load(store); items.append(item); _save(items, store)
    return item

def list_schedules(store=STORE):
    return _load(store)

def remove_schedule(schedule_id, store=STORE):
    items = _load(store)
    kept = [i for i in items if i["id"] != schedule_id]
    _save(kept, store)
    return len(kept) != len(items)

def due_schedules(now=None, store=STORE):
    now = now or datetime.now(timezone.utc)
    return [i for i in _load(store) if i.get("enabled")
            and datetime.fromisoformat(i["next_run"]) <= now]

def mark_run(schedule_id, now=None, store=STORE):
    """Call after a due task actually ran; advances next_run by one interval."""
    now = now or datetime.now(timezone.utc)
    items = _load(store)
    for i in items:
        if i["id"] == schedule_id:
            i["last_run"] = now.isoformat()
            i["next_run"] = (now + timedelta(seconds=i["interval_seconds"])).isoformat()
            _save(items, store)
            return i
    return None

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="AI PC Control schedules (records only; no auto control)")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("--every", required=True)
    a.add_argument("--prompt", required=True); a.add_argument("--budget", default="")
    sub.add_parser("list"); sub.add_parser("due")
    r = sub.add_parser("remove"); r.add_argument("id")
    args = p.parse_args()
    if args.cmd == "add":
        print(json.dumps(add_schedule(args.prompt, args.every, args.budget), ensure_ascii=False))
    elif args.cmd == "list":
        print(json.dumps(list_schedules(), ensure_ascii=False, indent=2))
    elif args.cmd == "due":
        print(json.dumps(due_schedules(), ensure_ascii=False, indent=2))
    elif args.cmd == "remove":
        print("removed" if remove_schedule(args.id) else "not found")
