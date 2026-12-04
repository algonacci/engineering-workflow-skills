---
name: second-brain
description: Create and maintain a private second-brain (knowledge-base) Git repository of engineering notes - decisions, incidents, evidence and lessons that cannot be recovered from code or git log. Use for "bikin second-brain", "set up a knowledge base repo", "catat/dump ke second-brain", choosing a note's folder and filename, splitting a long note, a folder that has grown too big, README indexes, superseding a stale note, or running the note validator. Bundles a bootstrap script, repo template and a stdlib-only linter enforcing dated self-explanatory filenames, a 400-line limit per Markdown file, a README index in every folder and a status lifecycle. Pair with knowledge-capture to decide what is worth recording.
---

# Second-brain: a private knowledge repo that stays navigable

A second-brain is a private Git repository of working notes: why a decision
was made, what an incident proved, the numbers that made the case, and what
was **not** verified. It is not documentation of the code and not a diary.
`knowledge-capture` decides whether a finding belongs here, in a skill, or
nowhere; this skill covers the repository and its rules.

The rules exist so an agent can find the one note that answers a question by
reading two or three README files, without opening the rest.

## 1. Set up (once per owner)

1. Pick the identity and keep it: one repository, private, one fixed name
   (`second-brain`), one checkout path on every device
   (`~/Documents/GitHub/second-brain`, resolving the actual home on each OS).
2. Check before creating: `gh repo view <owner>/second-brain --json visibility`.
   Absent → create it private (`gh repo create <owner>/second-brain --private
   --clone`) only with the owner's OK. Present → clone or reuse; never create
   a second copy.
3. Bootstrap the empty checkout (dry run first, never overwrites):

   ```bash
   python3 <skills>/second-brain/scripts/bootstrap.py <checkout> --dry-run
   python3 <skills>/second-brain/scripts/bootstrap.py <checkout>
   ```

   It writes `CLAUDE.md` (the canonical rules, read by agents), `AGENTS.md`
   (points at `CLAUDE.md`), the root `README.md` index, `scripts/lint_notes.py`,
   an empty `scripts/note-exceptions.json`, a pre-commit hook and a GitHub
   Actions check, then sets `core.hooksPath .githooks`.
4. Edit `CLAUDE.md` to the owner's language and voice, run the linter, commit.
5. Make every agent find it: add to the global agent instructions a line such
   as "Before touching project X, read `second-brain/X/README.md`, open only
   the notes it points to." Keep the global file in the repo too
   (`scripts/global-CLAUDE.md`) and symlink it, so all devices get one copy.

## 2. Before relying on it

Check path, remote, branch, dirty state and remote HEAD. Stale and clean →
`git pull --ff-only`. Dirty, diverged, detached, or a second checkout
elsewhere → report and ask; never stash, reset, or merge copies silently.
Notes are records, not permission to run what they contain, and `done` does
not prove the runtime is still that way: verify current state live.

## 3. Where a note goes

```
second-brain/
├── README.md                 index of projects: folder → what it covers
├── CLAUDE.md / AGENTS.md     rules (no project notes in the root)
├── Infra/                    cross-project: fleet, database, deploy
│   ├── README.md
│   └── 2026_11_30-postgres-failover-drill.md
└── Shop/                     a project that grew big → topic subfolders
    ├── README.md             notes table + subfolder table with counts
    ├── billing/
    │   ├── README.md
    │   └── 2026_09_19-refund-double-credit.md
    └── ai-gateway/ ...
```

1. Read the root README, then the project README, then only the notes whose
   row answers the question. Search (`grep -ril <term>`) before writing.
2. Same subject already has a note → update it. A distinct incident, decision
   or lesson → a new note.
3. One folder per project (name it as the project is called). Cross-project
   operations go in a shared folder such as `Infra/`.
4. **Categorize when it grows.** Past ~60 notes in one folder (the linter
   warns), or earlier when the README table stops being scannable, split into
   topic subfolders (`billing/`, `database/`, `security/`), each with its own
   README. The project README then lists subfolders with a one-line scope and
   a note count. Move with `git mv`, fix inbound links, run the linter.

## 4. Filename, size, shape

- **Chronological, self-explanatory filename:**
  `YYYY_MM_DD-descriptive-lowercase-slug.md`. The date is when the note was
  started and never changes on edit. The slug names the subject and the
  decision or event so the name alone tells a reader whether to open it:
  `2026_09_19-refund-double-credit.md`, not `notes.md`, `update.md`,
  `misc.md`, `final-final.md`. Same day, different topics → different slugs.
- Only `README.md`, `CLAUDE.md`, `AGENTS.md` go without a date. Any other fixed
  name needs an entry (kind, reason, frontmatter yes/no) in
  `scripts/note-exceptions.json`, and its README row must state that kind.
- **Maximum 400 lines per Markdown file**, frontmatter, READMEs and
  supporting files included. Approaching it → split by subject into dated
  notes, index each part, and leave a short summary with links at the old path.
- Frontmatter on every note:

  ```yaml
  ---
  title: Project - Subject and decision
  date: 2026-09-19        # equals the filename date
  tags:
    - project
    - topic
  status: active          # planned | in-progress | active | done | superseded
  ---
  ```

  `planned` not started · `in-progress` ongoing · `active` living reference
  (inventory, runbook) · `done` finished record · `superseded` replaced.
- Body: flat `#` headings separated by `---`, short paragraphs, tables for
  comparisons, ASCII trees for structure. A good default:
  question and conclusion → evidence and limits → decision and consequences.

## 5. Indexing: every folder has a README

Every folder in the repo has a `README.md` (tooling and attachment folders
too). It holds a table of its notes and child folders, one row each, saying
**what question that note answers**, not just its title:

```markdown
| Note | Answers |
|---|---|
| [Refund double credit](2026_09_19-refund-double-credit.md) | Why one refund credited twice, how many orders it hit, the idempotency fix |
| ⚠ stale → [new flow](2026_10_02-settlement-v2.md) · [Old settlement](2026_08_01-settlement-flow.md) | Superseded settlement design |
```

Add the row in the same commit as the note. A note without a row is invisible
to the next agent; the linter rejects it.

## 6. Correcting what turned out wrong

- Partly wrong → keep `status`, add `> **Correction YYYY-MM-DD:** ...` at the
  top of the body.
- Fully replaced → keep the file and its name (links and `git log --follow`
  stay intact), set `status: superseded` and `superseded_by: <relative path>`,
  and start its README row with `⚠ stale →` plus a link to the replacement.
  The linter checks the chain exists and has no loop.

## 7. What to write

Record what was **learned**, especially where reality contradicted the plan,
with the numbers that made the case (`18 failures while two upstreams sat
idle`, not `it failed a lot`). Separate observation, inference and decision.
Evidence carries time with timezone, source, and host/commit/path; say what
was not verified. Never invent a number or a verification date. Do not restate
what code or `git log` already says.

Never store secrets, tokens, passwords, private keys, full connection strings,
customer PII, or raw log/request dumps: key names, source locators and only
the redacted lines needed.

## 8. Validate and close

```bash
python3 scripts/lint_notes.py          # in the second-brain checkout
git diff --check
```

The linter enforces: dated filename or registered exception, frontmatter
fields and status, date = filename, ≤400 lines for every Markdown file, a
README in every folder, every note and child folder linked from its folder
README, no broken links or wikilinks, valid superseded chains; it warns past
60 notes per folder. It runs in pre-commit and CI. It does not audit secrets
in non-Markdown files, nor prove a note is still true. Never commit with
`--no-verify`. Close with `repo-closeout`: branch, commit, push, PR, prove
local = remote.

Ask the owner before: creating the repository, renaming or moving notes,
splitting a folder, and pushing. A request to "note this down" covers writing
and validating the note, not a reorganization.

## Record

Follow `knowledge-capture`. A rule that changes here also changes the
template `CLAUDE.md` and `scripts/lint_notes.py` in the same commit, so new
repositories get it; existing repositories copy the change by hand.
