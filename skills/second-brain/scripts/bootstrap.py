#!/usr/bin/env python3
"""Copy the second-brain template into a Git checkout without overwriting.

Usage: bootstrap.py <checkout> [--dry-run]
"""
import shutil
import subprocess
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "template"


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv
    if len(args) != 1:
        print(__doc__.strip())
        return 2
    dest = Path(args[0]).expanduser().resolve()
    if not (dest / ".git").exists():
        print(f"{dest}: not a Git checkout; clone or create the private repository first")
        return 1

    planned, skipped = [], []
    for src in sorted(p for p in TEMPLATE.rglob("*") if p.is_file()):
        rel = src.relative_to(TEMPLATE)
        (skipped if (dest / rel).exists() else planned).append(rel)
    for rel in planned:
        print(f"{'would write' if dry else 'write'}  {rel}")
    for rel in skipped:
        print(f"keep   {rel} (exists)")
    if dry:
        return 0

    for rel in planned:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(TEMPLATE / rel, target)
    subprocess.run(["git", "-C", str(dest), "config", "core.hooksPath", ".githooks"], check=True)
    print("core.hooksPath = .githooks")
    lint = subprocess.run([sys.executable, str(dest / "scripts/lint_notes.py")])
    return lint.returncode


if __name__ == "__main__":
    sys.exit(main())
