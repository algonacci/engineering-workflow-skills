---
name: agent-history-review
description: Audit local prompt and session history across OpenCode, Claude Code, Codex, Cline, Grok Bot, CommandCode, ZCode, Gemini, Antigravity, Windsurf, or related agents to improve workflow and discover reusable skills. Use when the owner asks to read their prompts, find recurring work, compare agent traces, mine history, or turn habits into skills. Verify authorship and schemas, redact sensitive data, compare against existing skills, and report evidence rather than dumping raw transcripts.
---

# Agent history review

This is a read-only evidence workflow. The purpose is to discover repeated
workflows and missing guardrails, not to publish the owner's raw conversations.
Local agent stores differ by version, profile, and operating system. File names
alone do not prove that a record is an owner prompt.

## 1. Inventory before reading

1. Detect host, OS, user, home directory, and requested time/source scope.
2. List candidate stores and formats. Typical evidence includes Claude
   `history.jsonl` and project JSONL, Codex history/sessions, OpenCode SQLite,
   Cline session JSON, Grok Bot blob replicas, ZCode SQLite, Gemini logs and
   Antigravity summaries. Treat Windsurf/Antigravity protobuf or binary blobs
   as unknown until a parser is verified. Cursor may have no local history even
   if an updater or extension exists.
3. Open stores read-only. For SQLite, make a consistent backup/snapshot before
   analysis; never edit or vacuum the live DB. Do not run a broad recursive
   dump when a schema/index query answers the question.
4. Record counts, date range, session count, format, and read limits. State
   which stores were not readable or were sampled only.

## 2. Establish authorship filters

Before counting prompts, inspect the local schema and role fields:

- exclude system/developer instructions, tool output, synthetic messages,
  compacted summaries, and copied environment/AGENTS content;
- exclude child/subagent sessions when the question is about owner habits;
- distinguish bot output from owner input in event streams;
- treat quoted logs, pasted prompts, customer messages, and AI-generated text
  inside a user message as content to classify, not automatically as owner
  behavior;
- deduplicate normalized imports and forks, while preserving source locators.

Do not trust an event named `send-message` or a generic `role=user` without
checking the product's schema. A coding harness may put worker prompts in a
user-role child session. Exclude the current audit and its generated excerpts.

## 3. Protect the corpus

- Keep raw history and database snapshots out of Git, chat, reports, and
  knowledge base. Use a temporary directory and delete it at the end.
- Redact secrets, tokens, passwords, private keys, connection strings, OTPs,
  customer PII, auth headers, and raw request bodies. Regex is not enough for
  multiline or opaque values; manually inspect every excerpt.
- Report key names and source paths, never secret values. Do not send raw
  history to an external model or MCP unless the owner explicitly approves a
  safe, redacted subset.

## 4. Mine recurring workflows

Normalize whitespace/case only for grouping; retain the original source
locator separately. Group by user intent and action sequence, such as:

- repeated closeout, commit/push, deployment, and “what is left” checks;
- repo-sebelah freshness, parity, mobile/backend synchronization;
- MCP server creation, aggregator registration, discovery, and safe-call tests;
- UI polish, visual review, responsive/overflow fixes;
- paper, slides, rebuttal, render, or camera-ready workflows;
- data import/reporting, model evaluation, and reproducible experiments;
- handoff to another worker or device;
- recurring corrections such as “jangan”, “bukan”, “gausah”, and scope resets.

Use counts as discovery signals, not proof of quality. Read representative
excerpts from multiple agents and dates. Separate a true repeated procedure
from repeated frustration caused by one broken repo or stale checkout.

## 5. Compare with the skill system

For each theme, classify it as:

1. covered by an existing skill;
2. a missing step/trap that belongs in an existing skill;
3. a genuinely new reusable skill;
4. a project-specific decision that belongs in the knowledge base;
5. too ambiguous or too rare to standardize.

A new skill candidate needs repeated evidence, a clear trigger, a bounded
output, and a verification method. Do not create a generic “prompt optimizer”
skill from vague keyword frequency. Prefer a small addition to an existing
skill when the procedure is the same.

## 6. Report

```markdown
# Agent history review

Host/time/scope: <evidence>
Sources read: <agent, path, format, limits>
Sources not read: <reason>
Corpus: <raw records, filtered owner inputs, unique groups>

## Findings
| Theme | Evidence count | Agents | Existing coverage | Recommendation |

## Candidate skills
| Name | Trigger | Output | Verification | Evidence locators |

## Reliability limits
- authorship filters: ...
- redaction/sampling: ...
- unknown formats: ...

## Next step
<one skill or existing-skill change to implement first>
```

If the owner asks to record the audit, follow `knowledge-capture`: update the
relevant project README, use a dated note, lint it, and commit/push only the
redacted evidence. Do not store the prompt corpus in the knowledge-base repository.

## Traps

- Bot replies and child-agent prompts can dominate counts if role/event fields are not verified → `knowledge-base/ops/2026_11_30-audit-prompt-agent-pongo.md`.
- A readable summary DB is not a readable transcript; label sampled summaries and binary stores honestly.

## Record

Follow `knowledge-capture` for what to trust and where to write lessons.
- A routine inventory needs no note.
- A completed owner-requested audit belongs in the relevant `knowledge-base/ops/` note with counts, limits, and redaction status.
