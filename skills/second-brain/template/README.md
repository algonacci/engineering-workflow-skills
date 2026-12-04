# second-brain

Private engineering notes: decisions, incidents, evidence and lessons that
cannot be recovered from the code or `git log`. Rules: [CLAUDE.md](CLAUDE.md).

## How to use

1. Find the project below, open its README, then only the notes whose row
   answers your question. Follow `superseded_by` on a superseded note.
2. Verify any claim about current state live; a note is a record.
3. Update an existing note when the subject matches. A new note is
   `YYYY_MM_DD-descriptive-slug.md` with frontmatter, plus a row in its
   folder README.
4. Every Markdown file stays under 400 lines; every folder has a README.
5. Run `python3 scripts/lint_notes.py` before committing.

## Projects

| Folder | Covers |
|---|---|
| [scripts](scripts/README.md) | Note validator and its exception list |
| [.githooks](.githooks/README.md) | Pre-commit hook that runs the validator |
| [.github](.github/README.md) | CI that runs the validator |
