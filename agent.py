#!/usr/bin/env python3
"""AI PC Control v1.2 — short, token-efficient commands for an MCP-capable AI.

Runs ONLY on the device owner's PC, only in a session the owner starts.
Dry-run is the default. Real control needs --live (CLI) or AI_PC_LIVE=1 (MCP).

Short commands (chain with ';'):
  S            screenshot (returned to the AI, blur regions applied)
  M x y        move mouse          L / R / D   left / right / double click
  T text       type text           K key       key or combo, e.g. K ctrl+c, K win+r
  W n          scroll              P           pause/stop now
  G            resume after the owner paused by moving the mouse
  X            end session
Example:  M 500 300;L;T hello;K enter

NO human-mouse simulation, NO anti-bot evasion: movement is direct and
plainly automated. If a program/site blocks bots or AI, respect the block
and stop; never disguise automation as a human.
"""
import hashlib
import json
import os
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = HERE / "audit.log"
CONFIG = HERE / "config.json"

# --- Approval policy -------------------------------------------------------
# normal: no ask. ask: owner must approve on screen. refuse: never do it.
REFUSE_WORDS = [
    # government / bank / payment (English + Arabic, generic categories)
    "bank", "payment", "checkout", "card number", "cvv", "iban",
    "government", "gov.", ".gov", "absher", "nafath", "أبشر", "نفاذ",
    "بنك", "دفع", "بطاقة", "حكومي", "حكومة",
]
ASK_WORDS = [
    "delete", "remove", "uninstall", "format", "password", "login",
    "sign in", "send", "subscribe", "sign up", "create account",
    "install", "download and run", "system settings", "registry",
    "حذف", "إزالة", "كلمة السر", "تسجيل الدخول", "إرسال", "اشتراك",
    "إنشاء حساب", "تثبيت", "إعدادات النظام",
]
ASK_KEYS = {"delete", "del", "alt+f4", "shift+delete", "ctrl+shift+delete"}


def classify(steps, window_title=""):
    """Return 'normal' | 'ask' | 'refuse' for a batch of steps."""
    text = window_title.lower()
    for s in steps:
        if s[0] == "type":
            text += " " + s[1].lower()
        if s[0] == "key" and s[1] in ASK_KEYS:
            return "ask"
    if any(w in text for w in REFUSE_WORDS):
        return "refuse"
    if any(w in text for w in ASK_WORDS):
        return "ask"
    return "normal"


def parse(line):
    steps = []
    for part in line.split(";"):
        part = part.strip()
        if not part:
            continue
        cmd, _, rest = part.partition(" ")
        cmd, rest = cmd.upper(), rest.strip()
        if cmd == "S":
            steps.append(("screenshot",))
        elif cmd == "M":
            x, y = rest.split()
            steps.append(("move", int(x), int(y)))
        elif cmd in ("L", "R", "D"):
            steps.append(({"L": "click_left", "R": "click_right",
                           "D": "double_click"}[cmd],))
        elif cmd == "T":
            steps.append(("type", rest))
        elif cmd == "K":
            steps.append(("key", rest.lower().replace(" ", "")))
        elif cmd == "W":
            steps.append(("scroll", int(rest)))
        elif cmd == "P":
            steps.append(("pause",))
        elif cmd == "G":
            steps.append(("resume",))
        elif cmd == "X":
            steps.append(("end",))
        else:
            raise ValueError(f"unknown command: {cmd}")
    if not steps:
        raise ValueError("empty command")
    return steps


def audit(event, detail=""):
    """Append-only audit log. Typed text is hashed, never stored raw."""
    rec = {"t": datetime.now(timezone.utc).isoformat(), "event": event,
           "detail": detail}
    try:
        with AUDIT.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _safe_steps(steps):
    out = []
    for s in steps:
        if s[0] == "type":
            h = hashlib.sha256(s[1].encode()).hexdigest()[:8]
            out.append(f"type(len={len(s[1])},sha={h})")
        else:
            out.append(str(s))
    return "; ".join(out)


def load_blur_regions():
    try:
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        return cfg.get("blur_regions", [])
    except (OSError, ValueError):
        return []


def ask_owner(message):
    """On-screen approval. No GUI available => deny (fail closed)."""
    try:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        ok = messagebox.askyesno("AI PC Control", message, parent=root)
        root.destroy()
        return bool(ok)
    except Exception:
        return False


class Session:
    """One owner-started session. Pauses if the owner moves the mouse."""

    def __init__(self, live=False):
        self.live = live
        self.paused = False
        self.ended = False
        self._expected = None      # last position WE set
        self._stop_watch = threading.Event()
        self._gui = None
        if live:
            import pyautogui
            pyautogui.FAILSAFE = True   # slam mouse to a corner = abort
            self._gui = pyautogui
            threading.Thread(target=self._watch_owner_mouse,
                             daemon=True).start()
        audit("session_start", f"live={live} os={sys.platform}")

    def _watch_owner_mouse(self):
        while not self._stop_watch.wait(0.15):
            if self.paused or self.ended or self._expected is None:
                continue
            try:
                x, y = self._gui.position()
            except Exception:
                continue
            ex, ey = self._expected
            if abs(x - ex) > 25 or abs(y - ey) > 25:
                self.paused = True
                audit("paused_owner_moved_mouse", f"at {x},{y}")

    def _window_title(self):
        if not self.live or sys.platform != "win32":
            return ""
        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            buf = ctypes.create_unicode_buffer(256)
            ctypes.windll.user32.GetWindowTextW(hwnd, buf, 256)
            return buf.value
        except Exception:
            return ""

    def screenshot_png(self):
        """PNG bytes with configured blur regions applied."""
        img = self._gui.screenshot()
        regions = load_blur_regions()
        if regions:
            from PIL import ImageFilter
            for r in regions:
                box = (r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"])
                img.paste(img.crop(box).filter(
                    ImageFilter.GaussianBlur(18)), box[:2])
        import io
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    def run(self, line):
        """Execute one short-command line. Returns (status, payload)."""
        steps = parse(line)
        names = {s[0] for s in steps}
        if "end" in names:
            self.ended = True
            self._stop_watch.set()
            audit("session_end")
            return "ended", "session ended by command"
        if "pause" in names:
            self.paused = True
            audit("paused_by_command")
            return "paused", "paused"
        if "resume" in names:
            self.paused = False
            self._expected = None
            audit("resumed")
            steps = [s for s in steps if s[0] != "resume"]
            if not steps:
                return "ok", "resumed"
        if self.paused:
            return "paused", ("owner moved the mouse; ask the owner, "
                              "then send G to resume")
        if self.ended:
            return "ended", "session already ended"

        level = classify(steps, self._window_title())
        audit("command", f"level={level} steps={_safe_steps(steps)}")
        if level == "refuse":
            audit("refused", _safe_steps(steps))
            return "refused", ("government/bank/payment category: refused. "
                               "The owner does this themselves.")
        if level == "ask" and self.live:
            if not ask_owner("The AI wants to do a sensitive action:\n"
                             + _safe_steps(steps) + "\nAllow?"):
                audit("denied_by_owner", _safe_steps(steps))
                return "denied", "owner denied this action"
            audit("approved_by_owner", _safe_steps(steps))

        if not self.live:
            return "dry-run", "DRY-RUN: " + _safe_steps(steps)

        shot = None
        for s in steps:
            name = s[0]
            if self.paused:
                return "paused", "owner took the mouse mid-batch"
            if name == "move":
                self._gui.moveTo(s[1], s[2], duration=0.15)
                self._expected = (s[1], s[2])
            elif name == "click_left":
                self._gui.click()
            elif name == "click_right":
                self._gui.rightClick()
            elif name == "double_click":
                self._gui.doubleClick()
            elif name == "type":
                self._gui.typewrite(s[1], interval=0.01)
            elif name == "key":
                keys = ["winleft" if k == "win" else k
                        for k in s[1].split("+")]
                self._gui.hotkey(*keys)
            elif name == "scroll":
                self._gui.scroll(s[1])
            elif name == "screenshot":
                shot = self.screenshot_png()
            time.sleep(0.05)
        if shot is not None:
            return "screenshot", shot
        return "ok", "done: " + _safe_steps(steps)


if __name__ == "__main__":
    live = "--live" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--live"]
    if not args:
        print('usage: python agent.py [--live] "M 500 300;L;T hello;K enter"')
        raise SystemExit(1)
    if live and not ask_owner("Start a LIVE AI control session on this PC?"):
        print("owner declined live session")
        raise SystemExit(1)
    status, payload = Session(live=live).run(args[0])
    print(status, payload if isinstance(payload, str) else "<png bytes>")
