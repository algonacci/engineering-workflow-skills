---
name: ai-worker-handoff
description: Hand work from one agent to another AI worker (opencode, Codex, Cline, another Claude session/account/device) and review what comes back. Use for "minta prompt pengantar / trigger prompt buat AI worker", "kasih prompt buat agent lain", "spawn N agent, lo orkestrator", "lanjut di akun/device lain, bikinin handoff", "baca docs/worker/PROTOKOL.md", or any repo with docs/worker/ inbox/outbox. Covers the file channel (inbox/outbox/STATUS), a one-off brief, a session handoff, parallel workers, and the reviewer's acceptance check.
---

# AI worker handoff: brief → worker → report → review

The owner runs a reviewer agent that writes tasks and a worker agent that
codes. Every handoff the owner had to re-type rules into is a defect in the
brief. Goal: the owner says one sentence to the worker, and the worker has
everything else in files.

## 0. Pick the mode

| Situation | Mode |
|---|---|
| Repo has `docs/worker/PROTOKOL.md` | **A. File channel**: write a task in `inbox/` |
| One task, no channel, owner wants text to paste | **B. One-off brief**: raw Markdown in the reply |
| Limit/device/account switch mid-task | **C. Session handoff**: state + next steps |
| Several workers at once | **D. Parallel**: one task file per worker, disjoint files |
| A repo that will get more than ~3 worker tasks | set up mode A (§5) first |

## 1. Fixed rules every worker gets

Put these in the repo's `PROTOKOL.md` (mode A) or at the top of the brief
(B/C/D) so the owner never types them again. The repo's protocol wins if it
says otherwise.

- Start with `git fetch origin && git pull --ff-only`; read `PROTOKOL.md`,
  `KEPUTUSAN.md` (decisions already final; don't re-ask them) and the task.
- Branch: the one the task names (e.g. `v3`) or a feature branch. Not
  `main`, no merge, no deploy, no production migration, unless the task says
  so explicitly.
- Do the **lowest-numbered** task with status `dikirim`; skip `antre`.
- Stop at the stop point written in the task. If the task contradicts the
  actual code or `KEPUTUSAN.md`, stop and report; do not guess a product
  decision.
- Production is read-only (SELECT); no personal data rows, no `.env` values,
  no credentials in output, commits or reports. Refer to secrets by key name
  and location (`secret-store/hosts/<node>/<app>/.env`, the configured local secret manager).
- Commit only your own files (`git commit -- <paths>`, never `git add -A`);
  no `stash`/`reset` of others' changes in a shared checkout. One worktree per
  parallel worker.
- Report with the real commit SHA(s), the commands/tests run as evidence,
  verified facts vs assumptions, decisions taken outside the task, and open
  questions ordered by impact, each with a recommendation.

## 2. Brief template (modes A, B, D)

```markdown
# NNN — <judul tugas>
Repo: <Org/Repo> · branch: <branch> · dasar: <commit SHA saat brief ditulis>

## Tujuan
<1–3 kalimat: hasil yang dilihat pengguna, bukan langkah>

## Konteks yang sudah pasti
- <keputusan, file, pola repo sebelah yang harus diikuti (path)>

## Kerjakan
1. <langkah konkret, file/route/tabel yang disentuh>

## Jangan
- <batas: perilaku yang tidak boleh berubah, file yang tidak disentuh>

## Selesai bila
- <kriteria terukur: tes X lulus, endpoint Y 200, tampilan Z>

## Titik berhenti
<kapan berhenti dan lapor, mis. "setelah PR dibuka, jangan merge">

## Laporan
Tulis di `docs/worker/outbox/NNN-<slug>.md` (atau balas di chat untuk mode B):
ringkasan ≤8 baris, SHA commit, bukti tiap klaim, fakta vs asumsi,
pertanyaan terbuka + rekomendasi.
```

Fill **Konteks** from what this session already read (paths, SHAs, decisions);
the worker has none of this conversation. Write the brief in Indonesian unless
the worker or repo needs English.

## 3. Deliver it

- **Mode A:** write `docs/worker/inbox/NNN-slug.md`, add the row to
  `STATUS.md` as `dikirim` (or `antre` if it must wait), commit only those
  files as `docs(worker): tugas NNN <slug>`, push. Then give the owner the
  trigger sentence: *"Baca docs/worker/PROTOKOL.md lalu kerjakan tugas
  terbaru di docs/worker/inbox/."*
- **Mode B/C/D:** print the full prompt **in the reply, in one fenced
  `markdown` block**, ready to copy. A file path alone is not a prompt; the
  owner repeatedly had to ask "mana prompt nya / minta raw nya".
- **Mode C (session handoff):** commit and push WIP first (or say exactly
  what is uncommitted and where). The prompt states: repo + branch + last SHA,
  what is done (with evidence), what is left in order, decisions made with
  the owner, traps already hit, and which skills to read. No secrets.
- **Mode D (parallel):** split by files/modules that do not overlap; each
  worker gets its own task number, branch and worktree. Say which tasks can
  run together and which wait (`antre`). Give one trigger sentence per worker.

## 4. Review what comes back (reviewer's job)

The report is a claim, not proof. Before accepting:

1. `git fetch` and read the **diff** of the reported SHAs, not the report.
2. Re-run the tests/commands the report cites; spot-check one claim against
   real behaviour (staging, endpoint, UI) when the task changes behaviour.
3. Check the fixed rules (§1): branch, no `main`/deploy/prod writes, no
   secrets or PII in commits/report, stop point respected.
4. Set status in `STATUS.md`: `diterima`, `diterima sebagian (sisa di NNN)`
   or `revisi`, with the evidence in one line. Remaining defects become the
   next numbered task, not a chat message.
5. Tell the owner the result in RESULT / OBSTACLES / NEXT, Indonesian, and
   which decisions are theirs (ask them; don't decide product questions).

## 5. Set up a channel in a new repo

Copy the shape of `reference-repo/docs/worker/` (reference implementation):
`PROTOKOL.md` (flow + fixed rules + commit rules + report format),
`KEPUTUSAN.md`, `STATUS.md` (status flow `antre → dikirim → dikerjakan →
lapor → diterima | revisi`), `inbox/`, `outbox/_TEMPLATE.md`, `evidence/`.
Adapt branch, test command, staging/migration gate and data-privacy rules to
that repo; don't copy reference-repo-specific rules blindly.

## Traps

- Status rows out of order (a later task `dikirim` before an earlier one is
  done) blocks the worker on the lowest number; keep not-yet-ready tasks `antre`.
- Workers write "fixed/tested" without evidence; the reviewer repeatedly
  found defects in accepted-looking reports → `reference-repo/docs/worker/STATUS.md`.
- A brief that says "follow the other repo" without a path makes the worker
  guess; name the file and commit.
- The owner sometimes pastes keys into the conversation; never copy them into
  a brief. Point to the configured secret manager and flag the exposure to the owner.

## Record
Follow `knowledge-capture` for what to trust and where to write.
- Task/report history lives in the repo's `docs/worker/`; it needs no
  knowledge-base note.
- A product/architecture decision reached during review goes to the repo's
  `KEPUTUSAN.md`; a lesson that applies beyond the repo goes to
  `knowledge-base/<project>/`.
- A new recurring handoff failure becomes one line under Traps here.
