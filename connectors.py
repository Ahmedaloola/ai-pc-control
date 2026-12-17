#!/usr/bin/env python3
"""Connectors-first guidance (v1.2).

Order of preference for ANY program/service, before touching the mouse:
  1. Official API / MCP server / plugin / connector the owner already has
  2. Official CLI or file format (import/export)
  3. The program's own automation/shortcuts
  4. Mouse + keyboard via short commands (last resort)

This is guidance data only: it holds no credentials and connects to nothing.
The owner connects accounts themselves; secrets never pass through here.
If a site/program blocks bots/AI, respect that: do not evade detection.
There is NO human-mouse simulation in this project.
"""

ORDER = ["api_mcp_plugin", "cli_or_file", "app_automation", "mouse_keyboard"]

# Generic categories (not an endorsement list); owner fills real connectors.
KNOWN = {
    "browser": ["browser MCP/extension the owner installed", "then mouse"],
    "obs": ["obs-websocket (official)", "then mouse"],
    "blender": ["Blender Python scripting", "skills/blender", "then mouse"],
    "vscode": ["VS Code extensions / CLI", "then mouse"],
    "discord": ["official bot API with owner token in host panel", "never a user account"],
    "minecraft": ["server plugin/console/RCON the owner owns", "then mouse"],
    "whatsapp": ["official WhatsApp Business API only", "no personal-account automation"],
    "tiktok": ["official TikTok API only", "respect platform automation rules"],
    "email": ["Gmail/Outlook API or MCP connector", "then mouse"],
    "files": ["direct file access in owner-approved folders", "then mouse"],
}

def recommend(program):
    """Return ordered guidance for a program name (unknown -> generic order)."""
    key = str(program).strip().lower()
    if key in KNOWN:
        return {"program": key, "try_first": KNOWN[key], "order": ORDER,
                "note": "connectors first; mouse last; respect bot/AI blocks"}
    return {"program": key, "try_first": [
        "check for official API/MCP/plugin/CLI for this program",
        "load its skill from skills/ if present",
        "only then mouse/keyboard short commands"],
        "order": ORDER, "note": "connectors first; mouse last; respect bot/AI blocks"}
