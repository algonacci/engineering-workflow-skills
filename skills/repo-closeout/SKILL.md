---
name: repo-closeout
description: Close a piece of repo work without deploying it. Review and commit only this task's files, check whether a push triggers CD, push, prove local equals GitHub, and report what is done, not tested, left over, and the one next step. Use for "commit and push", "commit and push deh/dulu aja", "jangan lupa commit and push", "git status git add git commit", "sisa apa", "sisa apa lagi", "udah aman?", "dah beres semua?", or when finishing a task the owner already asked to push. Status questions alone are read-only. Not for deploying (app-redeploy, the matching deployment skill), opening a worker's task or handing off a session (ai-worker-handoff), or deciding where lessons go (knowledge-capture).
---

# Repo closeout: review → commit → push → prove → say what is left

The owner ends most work with "commit and push", then "sisa apa?" or "aman?".
Answer those before they are asked.

## 1. Read the request

| Owner says | Do |
|---|---|
| "sisa apa", "udah aman?", "dah beres?" | §2 and §5 only. Read-only: no commit, push or fix |
| "commit" | §2–§3, no push |
| "commit and push" | §2–§5 |
| "commit and push, deploy" / "rebuild" | `app-redeploy` (it does its own commit and push) |
| "gas", "lanjut", "boleh" | do the **one next step** written in the last report, nothing wider |

"Gas" is an answer to what was proposed. If the last message offered several
options or none, pick only a read-only or easily reversed step, or ask. It never
adds permission to deploy, migrate production, delete data, rotate a secret,
force-push or merge a worker branch.

## 2. See what is there

1. Work in the actual repo, not its container folder (`workstation-repos`).
   When several repos were touched, list them all and close each one.
2. `git status -sb`, `git diff`, `git diff --cached`, plus the content of
   untracked files that belong to the task. `git fetch` to see ahead/behind.
3. Separate this task's changes from everything else. Files changed by the
   owner, another agent or an earlier session stay untouched and are reported.
   If one file mixes both, stage only the task's hunks; ask if they can't be
   separated.
4. Read the repo's `AGENTS.md`/`CLAUDE.md` and, where it exists,
   `docs/worker/PROTOKOL.md` for branch and commit rules. Those rules win.

## 3. Commit

- Stage by path (`git add -- <paths>`), never `git add -A` or `git add .`.
  Files already staged by someone else stay out of the commit
  (`git commit -- <paths>` for whole files).
- Read the staged diff for `.env` files, keys, tokens, customer data, dumps,
  build output and large binaries. If one is a secret, stop and follow
  `secret-handoff`; don't print the value.
- Run the check the repo requires (pre-commit, lint) and the smallest check
  that covers a risky change. Don't add tests nobody asked for, and don't use
  `--no-verify` to get past a failure.
- One commit per logical change, in the repo's existing message style.

## 4. Push

1. **Does this push deploy?** Before pushing, read `.github/workflows/`
   (triggers, branch and path filters) and the repo's deploy note. Cloudflare
   Pages, Vercel and similar can deploy from a Git integration with no
   workflow file, so check the repo docs or project settings too. If the push
   would deploy to production and the owner asked only for "commit and push",
   say so and wait for an OK. With that OK, follow `app-redeploy`.
   If it can't be determined, say that instead of assuming it is safe.
2. Branch: the one the task or protocol names. Direct to `main` is the
   owner's default only in their own repos with no other rule. Never move
   worker-branch work to `main` here.
3. Behind origin: `git pull --ff-only` when the tree allows it. If diverged,
   or if local changes block the pull, stop and report. No stash, reset,
   rebase or force-push without an OK.
4. Push, then compare `git rev-parse HEAD` with
   `git ls-remote origin refs/heads/<branch>`. A successful push message is
   not the proof; matching SHAs are. If CI runs, report its real state
   (passed, failed, still running).

On a Mac or Windows reached over SSH, HTTPS push can fail because the
credential store is locked → `workstation-fanout`.

## 5. Report

Indonesian, short, one row per repo if there are several:

```markdown
**Selesai:** <hasil yang dilihat owner> · `<repo>` `<sha>` di `<branch>`, lokal = GitHub
**Belum dites:** <yang belum dijalankan, atau "tidak ada">
**Sisa:** <yang belum selesai, file orang lain yang tidak disentuh, blocker>
**Langkah berikutnya:** <satu langkah konkret yang bisa dijawab "gas">
```

- "Aman" needs evidence from this session. Say what was checked, what failed
  and what was not checked. Pushed is not deployed, and deployed is not tested.
- "Sisa" comes from the request, the diff and the repo's task list
  (`STATUS.md`, PRD, TODO), not from memory. Keep unfinished work separate
  from new ideas; don't invent work so the list isn't empty.
- If nothing is left, say so and leave out the next step.
- The next step states its effect when it isn't local, e.g. "deploy `<sha>`
  ke production hosts", so "gas" approves something specific.
- A long session with a finished milestone: suggest Mode C of
  `ai-worker-handoff` for the next topic.

## Traps

- A repo whose CD deploys on push turns "commit and push" into a release, and
  some CDs skip migrations → `the project deployment note`.
- Several agents can share one checkout; `git add -A` commits another agent's
  half-finished work under this task's message.

## Record
Follow `knowledge-capture` for what to trust and where to write.
- A routine commit and push needs no note; say so only if the owner asked for one.
- A repo found to deploy on push goes in that project's deploy note in
  the knowledge-base repository; a new recurring trap becomes one line under Traps here.
