# Engineering workflow skills

Portable, provider-neutral workflow skills for AI coding agents and developers.

## Included skills

| Skill | Use it for |
|---|---|
| [agent-history-review](skills/agent-history-review/SKILL.md) | Auditing agent histories safely and finding repeatable workflows |
| [ai-worker-handoff](skills/ai-worker-handoff/SKILL.md) | Briefing, coordinating and reviewing work from another AI worker |
| [cross-repo-contract-parity](skills/cross-repo-contract-parity/SKILL.md) | Comparing API contracts across sibling repositories or clients |
| [knowledge-capture](skills/knowledge-capture/SKILL.md) | Deciding what operational knowledge to record and where |
| [repo-closeout](skills/repo-closeout/SKILL.md) | Reviewing, committing, pushing and proving repository closeout |
| [second-brain](skills/second-brain/SKILL.md) | Creating and maintaining a private knowledge-base repository: dated filenames, 400-line limit, README indexes, linter and bootstrap template |
| [spec-first](skills/spec-first/SKILL.md) | Turning product intent into a reviewed specification before code |

Each skill is self-contained and uses placeholders such as
`<knowledge-base-checkout>`, `<project>`, and `<reference-repo>` where a
repository's local names differ.

## Installation

Copy the skill directories into the skill directory used by your agent, or
use the installation mechanism provided by that agent. Keep the `SKILL.md`
frontmatter intact so trigger discovery can use each skill's `name` and
`description`.

## Design principles

- Verify repository identity and freshness before relying on sibling code.
- Separate evidence, inference and decisions.
- Keep secrets, credentials, customer data and raw private histories out of
  reports and commits.
- Prefer bounded workflows with explicit stop points and reproducible checks.
- Treat a successful command as evidence for that command, not proof of a
  broader operational claim.

MIT licensed. See [LICENSE](LICENSE).
