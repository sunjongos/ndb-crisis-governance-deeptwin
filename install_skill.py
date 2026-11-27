#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
install_skill.py — 1-Line Portable Installer for Hospital Crisis Governance Deep Twin v2.0
==========================================================================================
Installs `ndb_crisis_governance_deeptwin` into Antigravity IDE, Claude Code, Cursor, Codex,
or OpenClaw skill directories, initializes the 0-dependency SQLite ontology DB, builds the
interactive HTML Cockpit, and registers `/crisis-deeptwin` slash workflow.

Usage:
    python install_skill.py
    python install_skill.py --target "./my-workspace/.agents/skills" --no-shortcut
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_NAME = "ndb_crisis_governance_deeptwin"
REPO_ROOT = Path(__file__).resolve().parent
EXCLUDE = {".git", "__pycache__", ".pytest_cache", "local_hospital_profile.json"}


def detect_default_target() -> Path:
    home = Path.home()
    candidates = [
        home / ".gemini" / "antigravity" / "skills",
        home / ".claude" / "skills",
        home / ".agents" / "skills",
    ]
    for c in candidates:
        if c.parent.exists():
            return c / SKILL_NAME
    return home / ".agents" / "skills" / SKILL_NAME


def copy_skill_tree(src: Path, dst: Path) -> None:
    if src.resolve() == dst.resolve():
        print(f"[INFO] Source and destination are identical ({dst}); skipping file copy.")
        return
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        if item.name in EXCLUDE or item.suffix in (".pyc",):
            continue
        target_item = dst / item.name
        if item.is_dir():
            if target_item.exists():
                shutil.rmtree(target_item)
            shutil.copytree(item, target_item, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "local_hospital_profile.json"))
        else:
            shutil.copy2(item, target_item)


def main() -> int:
    ap = argparse.ArgumentParser(description="Install Hospital Crisis Governance Deep Twin Skill v2.0")
    ap.add_argument("--target", type=str, default=None, help="Target skill installation directory")
    ap.add_argument("--no-shortcut", action="store_true", help="Skip copying Cockpit HTML shortcut to ~/Downloads")
    args = ap.parse_args()

    target_dir = Path(args.target).resolve() if args.target else detect_default_target()
    if target_dir.name != SKILL_NAME and (target_dir.name == "skills"):
        target_dir = target_dir / SKILL_NAME

    print(f"[1/3] Installing {SKILL_NAME} -> {target_dir}")
    copy_skill_tree(REPO_ROOT, target_dir)

    workflow_src = target_dir / "workflows" / "crisis-deeptwin.md"
    workflow_dst_dir = target_dir.parent.parent / "workflows"
    if workflow_src.exists() and workflow_dst_dir.parent.exists():
        workflow_dst_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(workflow_src, workflow_dst_dir / "crisis-deeptwin.md")

    print("[2/3] Initializing 0-Dependency SQLite Ontology & Verifying 16-Trap Benchmark...")
    agent_py = target_dir / "crisis_deeptwin_agent.py"
    subprocess.run([sys.executable, "-X", "utf8", str(agent_py), "--public-default", "--rebuild-db", "--status"], check=True)
    subprocess.run([sys.executable, "-X", "utf8", str(agent_py), "--benchmark"], check=True)

    print("[3/3] Generating Interactive Neurosymbolic Cockpit HTML...")
    cmd = [sys.executable, "-X", "utf8", str(target_dir / "scripts" / "generate_crisis_cockpit.py")]
    if not args.no_shortcut:
        cmd.append("--export-downloads")
    subprocess.run(cmd, check=True)

    print("\nInstallation verified! Launch CLI with:")
    print(f'  python -X utf8 "{agent_py}" --status')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
