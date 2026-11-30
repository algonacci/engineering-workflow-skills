---
name: cross-repo-contract-parity
description: Audit and align an API contract across sibling repositories, backend and mobile apps, frontend and backend, or a copied starter. Use whenever the owner says "repo sebelah", "tracking endpoint", "mobile ketinggalan backend", "samain API", "endpoint-nya sama nggak", or asks to compare routes, auth, payloads, responses, pagination, errors, or versions across repos. Produce an evidence-backed contract matrix and gap ledger before changing code.
---

# Cross-repo contract parity

An API can be syntactically present and still be incompatible. Compare the
contract that callers actually send and consume, not only route names. This
skill is for a backend/mobile pair, frontend/backend pair, service migration,
starter comparison, or a versioned API port.

## 1. Establish scope and freshness

1. List every repo, app, branch, directory, and role named by the owner. Do
   not silently add a third implementation because it looks related.
2. Read `AGENTS.md`/`CLAUDE.md` in each repo and use `workstation-repos` to
   verify the checkout, remote, branch, dirty state, and upstream freshness.
   Pull only clean tracking branches. Preserve unrelated work.
3. Decide the comparison direction:
   - backend is the source of truth when the client must consume a deployed
     API;
   - the approved API specification is the source of truth when one exists;
   - a migration needs a compatibility window when both versions are live.
4. If no source of truth is established, report the competing evidence and
   stop before changing either side. A route that exists in code is not proof
   that it is supported.

Write the scope in one sentence before searching, for example:
`Compare the backend API against its mobile client for the employee list and attendance flows; audit only.`

## 2. Build the contract inventory

Search code, route registration, schemas, OpenAPI/README files, tests, and
client call sites. For each operation record:

| Field | Evidence to capture |
|---|---|
| Identity | domain, feature, operation, method, path, version/prefix |
| Request | auth, headers, query, path params, body shape, required/optional/null semantics, date and money formats |
| Response | status codes, envelope, data types, nullable fields, enum values, pagination, ordering |
| Failure | validation shape, auth/permission failures, not-found, conflict, rate-limit, retry semantics |
| Client use | caller path, serializer/model, assumptions, empty/loading/error handling |
| Compatibility | minimum app version, feature flag, migration or fallback requirement |

Use actual field names and file:line locators. Distinguish:

- **VERIFIED** — observed in route/schema/test/call-site or a safe local
  request;
- **DOCUMENTED** — stated in a README/spec but not proven in code or runtime;
- **INFERRED** — likely from naming or a sibling pattern;
- **MISSING** — no evidence found;
- **CONFLICT** — sources disagree.

Never paste secret values, customer rows, access tokens, or full connection
strings into the matrix. Record env key names and secret paths only.

## 3. Compare behavior, not spelling

Create one row per operation and classify each difference:

| Result | Meaning |
|---|---|
| MATCH | method, path, request, response, failures, and client use agree |
| PATH GAP | route or version differs |
| REQUEST GAP | field, type, requiredness, encoding, or format differs |
| RESPONSE GAP | envelope, field, type, status, pagination, or enum differs |
| AUTH GAP | token/header/role/tenant behavior differs |
| ERROR GAP | client cannot parse or correctly present a server failure |
| STALE CALLER | client calls a removed, renamed, or older operation |
| UNVERIFIED | evidence is insufficient; do not label it compatible |

Check the high-risk mismatches explicitly:

- `id` versus string/number and date timezone/format;
- `null`, absent, empty list, and empty object semantics;
- `200` with an error envelope versus a real `4xx/5xx`;
- pagination cursor/page/limit and ordering;
- role, tenant, organization, and feature permission checks;
- upload, multipart, download, and filename/content-type behavior;
- generated clients and hand-written serializers;
- old app behavior during a rolling deploy.

## 4. Decide the change boundary

The default result is an audit and a prioritized gap ledger. Do not edit code
just because a mismatch is found. If the owner asks for implementation:

1. State which side is canonical and which compatibility behavior is intended.
2. Define the smallest batch and its acceptance checks. For a new behavior or
   breaking contract, use `spec-first` before implementation.
3. Change the contract owner first, then update consumers and tests in a
   compatible order unless the repository's release protocol says otherwise.
4. Run focused contract tests, serializer/model tests, and the relevant build.
   Test a real local or disposable integration path when status/envelope/auth
   behavior is the risk.
5. Re-run the matrix and leave no `REQUEST GAP` or `RESPONSE GAP` silently
   marked fixed without evidence.

Do not migrate production data, deploy, rotate secrets, or change a public
route as an implied consequence of a parity audit. Use the matching deploy or
database skill when explicitly requested.

## 5. Report

```markdown
# Contract parity — <source> vs <consumer>

Scope: <repos, branches, feature boundary>
Source of truth: <path or decision, and confidence>

## Summary
<matched count, gaps by severity, and the main risk>

## Matrix
| Operation | Status | Key difference | Evidence |

## Gap ledger
1. P0/P1/P2 — <gap>, impact, owner, recommended order

## Verified / unverified
- Verified: ...
- Unverified: ...

## Checks
- <command> — PASS/FAIL/NOT RUN

## Next step
<one concrete action or owner decision>
```

Do not call two APIs “the same” from matching method and path alone.

## Traps

- A sibling repo may be stale or on a different branch; a matching endpoint from an old checkout is not parity → `knowledge-base/ops/contract-parity-audit.md`.
- Counted route matches miss serializer and null/error differences; compare caller behavior and identity mapping, not only endpoint totals.

## Record

Follow `knowledge-capture` for what to trust and where to write lessons.
- A routine comparison needs no knowledge-base note.
- A confirmed contract decision belongs in the product/repo documentation; a cross-project trap belongs in `knowledge-base/<project>/` and this skill gets only the reusable trap line.
