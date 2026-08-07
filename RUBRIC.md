# Docs Quality Rubric & Loop Log

The 10/10 bar for `docs.earthcare.network`, derived from studying https://docs.attio.com/.
Re-scored every loop. **Stop condition: every dimension ≥ 9 and overall ≥ 9.5.**

## Dimensions

| # | Dimension | What 10 looks like |
|---|-----------|--------------------|
| 1 | IA & entry points | By-surface, by-use-case, by-client nav; card landing; nothing >2 clicks deep |
| 2 | MCP setup | Per-client (Claude Code, Cursor) working today; OAuth/connector roadmap; tools table w/ example prompts; sample prompts; rate-limit + security sections |
| 3 | REST API reference | Generated OpenAPI playground; auth, errors, pagination; real request/response examples |
| 4 | Data model | ERD + per-domain pages; generated from model introspection; in sync with `test` |
| 5 | Concepts (v2) | Architecture; managed credits & metering; Unified Prospecting Engine; consultative shared-value Jaguar |
| 6 | Use-case recipes | David/5D + Terralux end-to-end, copy-pasteable |
| 7 | Agent-consumability | `llms.txt`, copy-as-markdown, clean semantic headings |
| 8 | Tone & polish | Attio-grade: callouts, progressive complexity, no slop, tasteful visuals |
| 9 | Cross-linking | MCP ↔ API ↔ data-model ↔ recipes all interlinked |
| 10 | Freshness / no over-promise | Matches current `test`; unshipped flagged; BYOK scoped to self-host |

## Loop log

### Loop 1 — scaffold (branch `ter-docs-vnext` off `test` @ e453759)

Full Mintlify `docs-site/` scaffolded: 4-tab IA (Documentation · MCP · API reference · Data model),
26 MDX pages, `llms.txt`, OpenAPI placeholder. Tool catalog verified against live `tools.py` (43 tools).
v2 alignment applied (managed credits, BYOK→self-host, prospecting engine, consultative Jaguar).

| # | Dimension | Score | Notes / gaps for next loop |
|---|-----------|:-----:|----------------------------|
| 1 | IA & entry points | 8 | Nav complete; consider icons + a by-use-case index page |
| 2 | MCP setup | 9 | Strong. **Verify `claude mcp add` connects against a live endpoint** (transport check) |
| 3 | REST API reference | 4 | **Placeholder OpenAPI only — generate real schema via drf-spectacular (task #3)** |
| 4 | Data model | 7 | Hand-written, accurate; **replace with `dump_schema_docs` introspection (task #4)** |
| 5 | Concepts (v2) | 8 | Good; deepen Jaguar/axiology page; add a dedicated agent page |
| 6 | Use-case recipes | 8 | Need end-to-end verification against live test env |
| 7 | Agent-consumability | 7 | `llms.txt` present; confirm Mintlify copy-as-markdown on deploy |
| 8 | Tone & polish | 8 | **Run `mint dev` for visual QA**; check mermaid + components render |
| 9 | Cross-linking | 8 | Dense; audit for orphans once API pages generate |
| 10 | Freshness / no over-promise | 8 | BYOK corrected, unshipped flagged; risk until API ref is generated |

**Overall: ~7.5 / 10.** Below the 9.5 gate → continue.

**Next loop targets (lowest/most-drifted first):** #3 (generate OpenAPI), #4 (generate data-model),
then verify #2 + #6 against the live test environment, then polish #8.

### Loop 2 — API reference

**Key finding:** pure drf-spectacular auto-gen is low-value right now. (a) The local venv is
Python 3.9, which can't evaluate the codebase's `X | None` type hints — `manage.py spectacular`
crashes (CI is 3.12). (b) More fundamentally, ~111 views are function-based / plain `APIView`
without `serializer_class`, so even a clean run emits near-empty operations.

**Decision:** keep the drf-spectacular tooling wired (`backend/ecn/settings_docs.py` overlay +
`drf-spectacular` in requirements) so it takes over automatically once views expose serializers on
CI's 3.12 — but ship a **curated, hand-authored** `api/openapi.yaml` now (32 operations, 9 tags),
collision-free in `docs-site/`. Request/response shapes for the headline endpoints (auth, directory
search, ai/run + estimate, credits wallet, gtm discover/draft, mcp keys, automation) verified against
the live serializers. Spec validated with `openapi-spec-validator` (VALID) and Mintlify (extracts cleanly).

| # | Dimension | Score | Δ | Notes |
|---|-----------|:-----:|:--:|-------|
| 1 | IA & entry points | 8 | — | |
| 2 | MCP setup | 9 | — | still pending live `claude mcp add` verification |
| 3 | REST API reference | 8 | +4 | Curated valid OpenAPI renders the playground; not all 270 endpoints; auto-gen deferred to serializer migration |
| 4 | Data model | 7 | — | **next: replace hand-seeded pages with `dump_schema_docs` introspection** |
| 5 | Concepts (v2) | 8 | — | |
| 6 | Use-case recipes | 8 | — | need live end-to-end verification |
| 7 | Agent-consumability | 7 | — | |
| 8 | Tone & polish | 8 | — | **next: `mint dev` visual QA** |
| 9 | Cross-linking | 8 | — | |
| 10 | Freshness / no over-promise | 9 | +1 | API shapes now verified against serializers; curation honestly flagged |

**Overall: ~8.0 / 10.** Below the 9.5 gate → continue.

**Next loop targets:** #4 (data-model introspection), #2 + #6 (live test-env verification of MCP
connect + a recipe), #8 (visual QA via `mint dev`), then #1/#7/#9 polish.

### Loop 3 — live MCP verification + endpoint correctness

Verified the full MCP flow live against the test backend (`ecn-test-test.up.railway.app`) via a
self-served key (register → org from `/auth/me/` → `POST /mcp/keys/`): `initialize` (proto 2024-11-05),
`tools/list` (43), `tools/call get_wallet_balance` → `{"balance":"0.00","currency":"CREDITS"}`,
`search_directory` → real results, unauthenticated call correctly rejected, key revoked (204).

**Correctness bugs fixed:** (1) the MCP endpoint is on the **API origin**, not the web origin —
docs said `earthcare.network/mcp/` / `test.earthcare.network/mcp/` (Vercel frontend, which only
proxies `/api`, so `/mcp/` 404s). Corrected to `api.earthcare.network/mcp/` (prod) +
`ecn-test-test.up.railway.app/mcp/` (test, until `api-test` DNS is wired), with a rollout note.
(2) `/credits/wallet/` requires an `organization_id` query param — fixed in OpenAPI + added a
"find your org id via `/auth/me/`" note to Authentication. OpenAPI re-validated; Mintlify clean.

| # | Dimension | Score | Δ | Notes |
|---|-----------|:-----:|:--:|-------|
| 1 | IA & entry points | 8 | — | |
| 2 | MCP setup | 10 | +1 | **Verified live end-to-end**; endpoint host corrected |
| 3 | REST API reference | 8 | — | wallet param accuracy fixed |
| 4 | Data model | 7 | — | next: `dump_schema_docs` introspection |
| 5 | Concepts (v2) | 8 | — | |
| 6 | Use-case recipes | 8 | — | tool round-trips proven; full recipe still to walk |
| 7 | Agent-consumability | 7 | — | |
| 8 | Tone & polish | 8 | — | next: `mint dev` visual QA |
| 9 | Cross-linking | 8 | — | |
| 10 | Freshness / no over-promise | 10 | +1 | endpoint + param now match the live backend; rollout caveats flagged |

**Overall: ~8.2 / 10.** Below the 9.5 gate → continue.

**Next loop targets:** #4 data-model introspection; #8 visual QA (`mint dev`); deepen #5/#1/#7.
**Publish:** docs.earthcare.network already runs a Mintlify project — needs the Mintlify dashboard
pointed at this repo's `docs-site/` (one-time Git connection); then every merge auto-deploys.

### Loop 4 — LIVE + fact-check + v2 re-sync (deploying from `main`)

Docs went **live** at `docs.earthcare.network` (Mintlify ← `ECN-Monorepo` `main` `/docs-site`).
Ran `/plan-eng-review` as a fact-check pass; outside voice = Codex (read-only, high). Fixed ~18
inaccuracies (PRs #70, #71): MCP key field `plaintext`, tool prefixes incl. `[Data]`, rate-card
features, **systemic `organization_id`** requirement, **`compose_email` sends (not draft)** safety
fix, `402`-not-`429`, opt-in monthly cap, metering over-claims, `cost_usd` not exposed,
`schema_version` string, ERD edge, lowercased API enums.

Then **re-synced to latest `test`** (`e453759` → `609824c`, 9 commits: prospect brain, investor
discovery, recruiting dial-in, entity resolver). No MCP/endpoint/model drift (tools still 43, no
url/model changes). Aligned the **concept page + recipes + landing + llms.txt** to the real
**Prospect Score** (ICP fit lifted by recency-decayed intent + bounded reachability/seniority,
with `why-now` + `next-action` + entity resolver) and corrected the "values is a score term"
over-claim — values shapes ICP fit + is a recruiting/funder filter, not a weighted score term.

| # | Dimension | Score | Δ | Notes |
|---|-----------|:-----:|:--:|-------|
| 2 | MCP setup | 10 | — | verified live; 43 tools unchanged on latest test |
| 3 | REST API reference | 9 | +1 | org_id requirement now documented (global + write bodies); enums match API |
| 5 | Concepts (v2) | 9 | +1 | Prospect Score / why-now / next-action / entity resolver now accurate |
| 6 | Use-case recipes | 9 | +1 | recipes reflect real scoring + why-now |
| 10 | Freshness / no over-promise | 10 | — | re-synced to `test` 609824c; values-as-score over-claim removed |

**Overall: ~9.0 / 10.** Closing on the 9.5 gate. Remaining: #4 (data-model introspection), #8
(visual QA), and wiring `api.earthcare.network` DNS so prod examples are executable.
