#!/usr/bin/env python3
"""Validate a second-brain repository; stdlib only. Run with --errors for errors only."""
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
MAX_LINES = 400
MAX_NOTES_PER_DIR = 60
STATUSES = {"planned", "in-progress", "active", "done", "superseded"}
REQUIRED = ("title", "date", "tags", "status")
STANDARD = {"README.md", "CLAUDE.md", "AGENTS.md"}
DATED = re.compile(r"^(\d{4})_(\d{2})_(\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
LINK = re.compile(r"\]\(([^)\s]+)\)")
WIKI = re.compile(r"\[\[([^\]]+)\]\]")
IGNORED = {".git", ".claude", ".obsidian", "node_modules", "__pycache__"}


def frontmatter(text):
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    fm, key = {}, None
    for line in text[4:end].splitlines():
        match = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
        if match:
            key = match.group(1)
            if key in fm:
                return None
            fm[key] = match.group(2).strip().strip("'\"")
        elif key and line.strip().startswith("- "):
            fm[key] = (fm[key] + " " + line.strip()[2:]).strip()
    return fm


def prose(text):
    lines, fence = [], None
    for line in text.splitlines():
        mark = re.match(r"^\s*(`{3,}|~{3,})", line)
        if mark:
            token = mark.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None:
            lines.append(re.sub(r"`[^`\n]*`", "", line))
    return "\n".join(lines)


def managed_files(root):
    # Git includes tracked hidden tooling and excludes local vault/cache artifacts.
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        capture_output=True, check=True,
    )
    return sorted({root / name for name in result.stdout.decode("utf-8").split("\0")
                   if name and not (set(Path(name).parts) & IGNORED)})


def validate(root, files):
    original_root = root
    root = root.resolve()
    files = [root / path.relative_to(original_root) for path in files]
    errors, warnings = [], []
    manifest = root / "scripts/note-exceptions.json"
    try:
        exceptions = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
        if not isinstance(exceptions, dict):
            raise ValueError("expected an object")
        for rel, entry in exceptions.items():
            if (not isinstance(entry, dict) or not isinstance(entry.get("kind"), str)
                    or not entry["kind"] or not isinstance(entry.get("reason"), str)
                    or not entry["reason"] or not isinstance(entry.get("frontmatter"), bool)
                    or Path(rel).is_absolute() or ".." in Path(rel).parts):
                raise ValueError("each exception needs a relative path, kind, reason and boolean frontmatter")
    except (OSError, ValueError) as exc:
        return [f"scripts/note-exceptions.json: invalid ({exc})"], [], 0
    dirs = {root}
    for path in files:
        if not path.exists():
            errors.append(f"{path.relative_to(root)}: managed file missing")
        for parent in path.relative_to(root).parents:
            dirs.add(root / parent)
    for directory in sorted(dirs):
        if not (directory / "README.md").is_file():
            errors.append(f"{directory.relative_to(root)}: missing README.md")

    mds = [p for p in files if p.suffix == ".md" and p.is_file()]
    indexes, rows, metadata, stems = {}, {}, {}, {}
    for path in mds:
        stems.setdefault(path.stem, []).append(path)
    for path in mds:
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeError:
            errors.append(f"{rel}: invalid UTF-8")
            continue
        # Git symlinks checked out as a pointer file on Windows are instructions,
        # not notes. Both the pointer and a real symlink have a valid local target.
        if path.name == "AGENTS.md" and text.strip() == "CLAUDE.md":
            if not (path.parent / "CLAUDE.md").is_file():
                errors.append(f"{rel}: missing CLAUDE.md target")
        count = len(text.splitlines())
        if count > MAX_LINES:
            errors.append(f"{rel}: {count} lines (> {MAX_LINES})")
        clean = prose(text)
        targets = set()
        for target in LINK.findall(clean):
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
                continue
            filename = unquote(target.split("#")[0])
            if not filename:
                continue
            resolved = (path.parent / filename).resolve()
            targets.add(resolved)
            if not resolved.exists():
                errors.append(f"{rel}: broken link -> {target}")
        for wiki in WIKI.findall(clean):
            name = wiki.split("|")[0].split("#")[0].strip()
            if not name:
                continue
            candidates = (path.parent / name, path.parent / f"{name}.md", root / name, root / f"{name}.md")
            if any(p.exists() for p in candidates):
                continue
            matches = stems.get(name, []) if "/" not in name else []
            if len(matches) != 1:
                errors.append(f"{rel}: broken or ambiguous wikilink -> [[{name}]]")
        if path.name == "README.md":
            indexes[path.parent] = targets
            for line in clean.splitlines():
                for target in LINK.findall(line):
                    rows[(path.parent, (path.parent / unquote(target.split('#')[0])).resolve())] = line
            continue
        if path.name in STANDARD:
            continue
        match = DATED.fullmatch(path.name)
        exception = exceptions.get(rel)
        if not match and not exception:
            errors.append(f"{rel}: invalid dated filename; fixed-name documents need a registered exception")
        fm = frontmatter(text)
        if match or (exception and exception.get("frontmatter", True)):
            if fm is None:
                errors.append(f"{rel}: missing or malformed frontmatter")
                continue
            for key in REQUIRED:
                if not fm.get(key) or fm[key] in {"[]", "null", "~"}:
                    errors.append(f"{rel}: missing {key}")
            if fm.get("status") not in STATUSES:
                errors.append(f"{rel}: invalid status")
            try:
                date = datetime.date.fromisoformat(fm.get("date", ""))
                if match and date.isoformat() != "-".join(match.groups()):
                    errors.append(f"{rel}: date differs from filename")
            except ValueError:
                errors.append(f"{rel}: invalid date")
            metadata[path.resolve()] = fm

    for rel, item in exceptions.items():
        path = root / rel
        if not isinstance(item, dict) or not item.get("kind") or not item.get("reason"):
            errors.append(f"{rel}: exception needs kind and reason")
        if path not in mds:
            errors.append(f"{rel}: unused exception")
        if DATED.fullmatch(path.name) or path.name in STANDARD:
            errors.append(f"{rel}: unnecessary exception")

    for directory in sorted(dirs - {root}):
        targets = indexes.get(directory.parent, set())
        if directory.resolve() not in targets and (directory / "README.md").resolve() not in targets:
            errors.append(f"{directory.relative_to(root)}: not indexed by parent README")
    per_dir = {}
    for path in mds:
        if path.name in STANDARD:
            continue
        rel = path.relative_to(root).as_posix()
        if path.resolve() not in indexes.get(path.parent, set()):
            errors.append(f"{rel}: not indexed by folder README")
        if rel in exceptions and exceptions[rel].get("kind", "") not in rows.get((path.parent, path.resolve()), ""):
            errors.append(f"{rel}: README row must state exception kind")
        if DATED.fullmatch(path.name):
            per_dir[path.parent] = per_dir.get(path.parent, 0) + 1
    for directory, count in per_dir.items():
        if count > MAX_NOTES_PER_DIR:
            warnings.append(f"{directory.relative_to(root)}: {count} notes (> {MAX_NOTES_PER_DIR})")

    replacements = {}
    for path, fm in metadata.items():
        rel = path.relative_to(root).as_posix()
        by = fm.get("superseded_by")
        if fm.get("status") == "superseded":
            target = (path.parent / by).resolve() if by else None
            if target not in metadata:
                errors.append(f"{rel}: superseded_by must name a validated note")
            else:
                replacements[path] = target
            row = rows.get((path.parent, path), "")
            if "⚠ stale" not in row:
                errors.append(f"{rel}: superseded README row lacks stale marker")
            if target and target not in {(path.parent / unquote(t.split('#')[0])).resolve() for t in LINK.findall(row)}:
                errors.append(f"{rel}: stale README row lacks replacement link")
        elif by:
            errors.append(f"{rel}: superseded_by without superseded status")
    for start in replacements:
        seen, current = set(), start
        while current in replacements:
            if current in seen:
                errors.append(f"{start.relative_to(root)}: supersession cycle")
                break
            seen.add(current)
            current = replacements[current]
    return sorted(set(errors)), sorted(set(warnings)), len(mds)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        errors, warnings, count = validate(ROOT, managed_files(ROOT))
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: cannot enumerate repository: {exc}")
        return 1
    for error in errors:
        print(f"ERROR  {error}")
    if "--errors" not in sys.argv:
        for warning in warnings:
            print(f"WARN   {warning}")
    print(f"\n{len(errors)} error, {len(warnings)} warning, {count} files checked")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
