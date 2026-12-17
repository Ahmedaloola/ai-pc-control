#!/usr/bin/env python3
"""Skills library loading (v1.2): one folder per program under skills/.

Load a skill ONLY when that program is needed, then ask the owner whether
to keep or delete it after use. Too many loaded skills can hurt answers.
Skills are plain Markdown guidance; they contain no credentials and grant
no permissions by themselves.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS_DIR = HERE / "skills"

def list_skills(skills_dir=SKILLS_DIR):
    skills_dir = Path(skills_dir)
    if not skills_dir.is_dir():
        return []
    return sorted(p.parent.name for p in skills_dir.glob("*/SKILL.md"))

def load_skill(name, skills_dir=SKILLS_DIR):
    """Return SKILL.md text for `name`, or None. Name is a folder name only."""
    name = str(name).strip().lower()
    if not name or "/" in name or "\\" in name or name.startswith("."):
        return None
    path = Path(skills_dir) / name / "SKILL.md"
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None
