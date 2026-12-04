# second-brain

Engineering notes, kept in git so they follow me across machines. Private
repository. These record decisions and what proved them wrong: the parts that
cannot be recovered by reading the code later.

## Identity

One repository, always private, always named `second-brain`, checked out at
`~/Documents/GitHub/second-brain` on every device. Before treating the
checkout as current, check path, remote, branch, dirty state and remote HEAD.
Refresh a stale clean checkout with `git pull --ff-only`; report anything
dirty, diverged or duplicated instead of stashing, resetting or merging.

Ask the owner before creating the repository, renaming, moving or splitting
notes, and pushing. A request to record something covers writing and
validating that note only.

## Layout

Start at [README.md](README.md): the project index. Each project has a folder;
cross-project operations live in a shared folder such as `Infra/`. Project
notes never sit in the root.

Every folder has a `README.md` with a table of its notes and child folders,
one row each, saying what question that note answers. Read it first; it is
cheaper than opening every file. Add the row in the same commit as the note.

When a folder passes about 60 notes, or its table stops being scannable,
split it into topic subfolders, each with its own README, and list them in
the parent README with a one-line scope and a note count.

## Conventions

Filenames are `YYYY_MM_DD-descriptive-lowercase-slug.md`, dated when the note
was started, never changed on edit. The slug names the subject and the
decision or event, so the filename alone says whether to open it. No `misc`,
`update`, `notes`, `final-final`. Same-day notes on different topics get
different slugs.

`README.md`, `CLAUDE.md` and `AGENTS.md` need no date. Any other fixed name is
registered in `scripts/note-exceptions.json` with kind, reason and whether it
carries frontmatter, and its README row states that kind.

Every note opens with frontmatter whose `date` equals the filename date:

```yaml
---
title: Project - Subject and decision
date: 2026-01-31
tags:
  - project
  - topic
status: planned | in-progress | active | done | superseded
---
```

`planned` not started; `in-progress` ongoing; `active` living reference that
is still updated (inventory, runbook, tracker); `done` finished record, not
proof the runtime is still that way; `superseded` replaced by another note.

A superseded note keeps its filename, gets `superseded_by: <relative path>`,
and its README row starts with `⚠ stale →` and a link to the replacement. A
note that is only partly wrong stays `active` with
`> **Correction YYYY-MM-DD:** ...` at the top of the body.

Body: flat `#` headings separated by `---`, short paragraphs, tables for
comparisons, ASCII trees for structure, blockquotes for a lesson worth
carrying forward.

Every Markdown file has a hard maximum of **400 lines**, frontmatter and
READMEs included. Split by subject, index each part, and keep a short summary
with links at the old path.

## Writing here

Record what was learned, especially where reality contradicted the plan,
with the numbers that made the case. Separate observation, inference and
decision. Evidence carries a timestamp with timezone, the source, and the
host, commit or path; say what was not verified. Never invent numbers or
freshness. Do not restate what the code or `git log` already says. Prefer
updating an existing note over adding a near-duplicate.

Never store secrets, tokens, passwords, private keys, full connection strings,
customer PII, or raw log/request dumps.

## Validation

`python3 scripts/lint_notes.py` runs in the pre-commit hook
(`git config core.hooksPath .githooks`, once per clone) and in CI. It rejects
invalid names or frontmatter, Markdown over 400 lines, folders without a
README, notes or folders missing from their README, broken links, and bad
superseded chains; it warns past 60 notes per folder. Never bypass it with
`--no-verify`. Passing it is not a secret audit or proof a note is current.
