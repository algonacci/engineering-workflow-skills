---
name: spec-first
description: Turn what the owner wants into a reviewed spec before writing code, then keep the implementation inside it. Use whenever building a new program, module, feature or significant behaviour change ("bikin fitur/aplikasi/modul X", "gue pengen ...", a PRD or brief to implement, "bikinin spec", "requirements.md", "invariants"), and whenever an agent is about to fill an undecided product choice on its own. Covers the specification/ folder (requirements.md, invariants.md, executable spec), the requirements template with out-of-scope as the agent's boundary, the review gate, and stopping to ask instead of exploring. Not for deploys, triage, infra ops, or small fixes whose expected behaviour is already unambiguous.
---

# Spec-first: maksud owner → spec → kode

Owner decision (29 Nov 2026): development goes through a spec first. AI output
kept missing what the owner wanted because agents explore without a boundary.
The spec is that boundary. Code that passes every test but drifts from the
owner's intent is still wrong.

Background and the wider verification flow:
`knowledge-base/spec-first-development.md`.

## 0. When this applies

| Task | Spec first? |
|---|---|
| New program, module, service, CLI | yes |
| New feature or behaviour change in an existing app | yes |
| Bug fix where correct behaviour is obvious and agreed | no; say what you assume |
| Deploy, triage, infra, secrets, docs, typo | no; use the matching skill |
| Owner explicitly says "langsung aja" | no |

## 1. Where the spec lives

In the repo, separate from code and from tests:

```text
specification/
├── requirements.md   owner's intent in human words, incl. out of scope
├── invariants.md     numbered rules that must always hold, each testable
└── <name>.spec.*     executable contract: preconditions, postconditions
```

The executable spec follows the repo's language (Go `*_spec_test.go` on
shared-platform modules, `*.spec.ts` in TS/Bun repos, or language-neutral
fixtures). If the repo has no `specification/`, create it.

## 2. Draft requirements.md

Two ways in, both normal:

- **Owner writes it directly.** Read it, then only point out gaps (missing
  out-of-scope, no concrete examples, untestable rules) as questions. Do not
  rewrite the owner's wording.
- **Owner explains in chat.** Interview until the template below can be
  filled, draft it, show it back; the owner corrects.

```markdown
# <Nama fitur>

## Tujuan
Satu paragraf, pakai bahasa owner. Pegangan kalau spec dan kode bertabrakan.

## Di luar scope
Apa yang TIDAK dibangun atau diubah di pekerjaan ini.

## Aktor dan alur
Siapa melakukan apa, urutannya.

## Contoh konkret
| Input / situasi | Hasil yang diharapkan |
|---|---|
| kasus normal | ... |
| kasus gagal / invalid | ... |

## Aturan
Rujuk ke ID di invariants.md (mis. INV-001).

## Keputusan terbuka
Yang belum dijawab owner. Jangan ditebak.
```

`Di luar scope` and `Contoh konkret` are the two sections that prevent most
drift: write them even when they feel obvious. Every invariant gets an ID
(`<DOMAIN>-<NNN>`, e.g. `CERT-BULK-001`), one sentence, and how it will be
checked (unit, property, conformance, integration, proof).

## 3. Review gate

1. Show the owner the draft (or its diff) and the open decisions as concrete
   questions with a recommended answer.
2. No implementation until the owner confirms the spec. A confirmed
   `Keputusan terbuka` item moves into the right section.
3. Commit the spec before or with the first code commit, so review can compare
   code to spec.

## 4. Implementing inside the spec

- Build only what `requirements.md` asks; nothing from `Di luar scope`.
- Hitting something the spec does not decide: stop and ask. Do not pick a
  behaviour and continue.
- Never edit the spec or weaken an invariant to make code pass. A spec change
  is its own reviewed change, said out loud to the owner.
- Verify against `invariants.md`, not against what the code happens to do.

## 5. Report

At the end, map each invariant to its result. `NOT VERIFIED` is not `FAILED`:
say which invariants have no evidence yet.

| Invariant | Check | Result |
|---|---|---|
| INV-001 | property test | PASS |
| INV-002 | - | NOT VERIFIED |

## Traps

- Brief written by another AI assumed the wrong runtime (Bun/TS for a Go
  module): check the repo and knowledge base before accepting a spec's tech
  choices → `knowledge-base/spec-first-brief-analysis.md`.
- Count-only invariants (`N input = N output`) miss swapped data; add an
  identity/mapping invariant whenever records are transformed.

## Record

Follow `knowledge-capture` for what to trust and where to write.
- The spec itself lives in the repo's `specification/`; it needs no
  knowledge-base note.
- A lesson about the spec-first process (a template section that kept being
  missed, a gate that did not work) goes here as a trap line and into
  `knowledge-base/`.
