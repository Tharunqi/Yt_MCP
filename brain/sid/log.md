# Work Log

Keep one entry per commit and fold intermediate implementation checkpoints
into that stage review. The FR-4/FR-5 live-check details are retained in
[[brain/tharun/projects/ai-session-2026-11-26-fr4-fr5-live-check]].

## 2026-11-25 — Commit 1: YouTube provider foundation

**Commit:** `8b6fbf7` — `feat: add YouTube provider`.

**Worked:** Added the official YouTube Data API provider boundary, environment-backed API key settings, video/channel identifier parsing, shared errors, typed public metadata, and fake-client unit tests. The provider supports video and channel details, bounded searches, and recent-upload sampling. Unit tests and Ruff passed.

**Did not work:** Live API behavior was not exercised in this commit; provider coverage used a fake client. FR-1 discovery was not implemented.

**Change for next stage:** Add explicitly opt-in live smoke tests while keeping ordinary tests and CI independent of YouTube availability.

Related: [[brain/sid/projects/youtube-mcp-discovery]], [[brain/sid/resources/youtube-mcp-requirements#FR-1|FR-1]], [[brain/sid/resources/youtube-mcp-requirements#FR-2|FR-2]].

## 2026-11-25 — Commit 2: live tests and Second Brain foundation

**Commit:** `4f66b54` — `docs: organize second brain and add live API tests`.

**Worked:** Added three opt-in public-data smoke tests for video details, channel details, and recent uploads. Established the PARA brain structure, entry point, distilled requirements and conventions, project and area notes, workflow skills, and root `AGENTS.md`. Sid later confirmed the live tests passed after setting `RUN_YOUTUBE_LIVE_TESTS=1` and rotating the API key.

**Did not work:** Live tests intentionally skip without the opt-in flag. An earlier failed request exposed the API key in a request URL; Sid rotated the key, and test failures now suppress request details. No issue or PR identifiers were available. Tharun and Viraj author their own contributor notes.

**Change for next stage:** Implement FR-1 as bounded metadata search and ranking, with quota preflight before API access. Keep live calls optional and secrets out of tracked files.

Related: [[brain/sid/projects/youtube-mcp-discovery]], [[brain/sid/resources/youtube-mcp-requirements]], [[brain/sid/index]], [[brain/sid/areas/team-collaboration]], [[brain/sid/resources/second-brain-conventions]].

## 2026-11-26 — Commit 3: FR-1 implementation

**Worked:** Completed the FR-1 MCP flow: seed validation, metadata-derived queries, bounded candidate collection, duplicate and seed removal, deterministic weighted ranking with reasons, and structured tool output. Added atomic SQLAlchemy quota reservations for separate standard and Search Queries buckets using the existing PostgreSQL service, per-request attempted-call accounting, settlement on success or failure, and Pacific-time quota days. Normal verification reports 32 passed and 3 opt-in live tests skipped; Ruff passes. Sid confirmed the provider live tests pass when explicitly enabled.

**Did not work:** Automated ledger tests use SQLite; PostgreSQL concurrency has not been verified against the running service. The ledger creates missing tables with SQLAlchemy metadata because migrations are deferred. Live tests cover the provider, not the complete FR-1 flow with PostgreSQL. Issue and PR identifiers remain TBD.

**Change for next stage:** Sync branch `sid` with `main`, preserve parallel FR-4/FR-5 work during conflict resolution, and submit the combined changes for review. Verify the ledger against PostgreSQL before relying on it in deployment. Keep the API key out of the container image and tracked files; inject it through the runtime environment when needed.

Related: [[brain/sid/projects/youtube-mcp-discovery]], [[brain/sid/resources/youtube-mcp-requirements#FR-1|FR-1]], [[brain/sid/resources/youtube-mcp-requirements#Quota model|Quota model]], [[brain/tharun/projects/ai-session-2026-11-26-fr4-fr5-live-check]], [[brain/sid/resources/second-brain-conventions]].

## 2026-11-27 — Commit 4: FR-1 SDLC and FR-2 implementation

**Goal:** Complete the SDLC workflow and validation artifacts for FR-1, then implement bounded FR-2 channel discovery.

**Worked:** Added project requirements, architecture and data model, five ADRs, development plan, MCP reference, traceability, test plan, skill evaluations, defect log, release checklist, ten official-source research notes, local workflow skills, CI build/lint/test/secret/documentation checks, and loopback-only local service ports. Implemented FR-2 bounded channel search/profile sampling and ranking, quota preflight estimation, provider reuse for resolved channel metadata, and unit/provider/MCP integration coverage.

**Did not work:** The initial live MCP test for `8vRhCUPB6Jk` returned no similar channels for TheCubicle. Testing a wider candidate cap confirmed the search itself yielded only the seed channel; the issue was long, branded queries and query ordering. After switching to cleaned channel-description, aggregated-tag, and concise-title queries, the same live test returned nine channels. An earlier sandboxed provider-test attempt was DNS-blocked. The local package build could not start because `build` is absent from the venv; Docker/PostgreSQL runtime behavior and concurrency remain unverified. No Issues/PRs or team review exist yet.

**Review:** Worked: FR-1 acceptance and quota behavior are traceable through SRS, ADRs, code, tests, and Brain notes; FR-2 is bounded, covered by unit tests, and now returns live channel candidates for this seed. Focused query construction fixed the empty-result case without widening the candidate cap. Did not: an earlier AMD seed showed sponsor-description noise, some channel matches remain low-scoring, and local package build, Docker, PostgreSQL concurrency, policy review, and team review remain outstanding. Change next: assess more representative seeds and consider a minimum quality threshold before submission.

**Final verification:** The full suite reported 68 passed and 5 opt-in live tests skipped. The revised live MCP test passed using direct channel URL `https://www.youtube.com/@gameranxTV` with `safeSearch=none`; FR-2 generated `we make videos video games` and `gta things we do game`, and results still included Blippi Plays. This was not compared against `safeSearch=moderate` with identical code and queries, so the safety-filter effect remains unisolated. Package build, Docker service/PostgreSQL MCP smoke, and PostgreSQL concurrency remain unverified.

AI session summary: [[brain/sid/projects/ai-session-2026-11-27-sdlc-deliverables]].

## 2026-11-28 — Commit 5: shared text scoring and Sid diagrams

**Worked:** Extracted shared tokenization, ordered overlap explanations, and Jaccard scoring into `src/youtube_mcp/common/text_similarity.py`; FR-1 and FR-2 now use these helpers while keeping feature-specific stop words, query construction, and weights. Added UML, data-flow, and use-case diagram notes scoped only to Sid's FR-1/FR-2 work and the shared scoring refactor, and linked them from Sid's index and discovery project note.

**Did not work:** The first full test run failed during collection because `AbstractSet` was imported from `collections.abc`. Importing it from `typing` fixed the issue. The diagrams were initially broader than Sid's contribution; they were revised to exclude other contributors' work and project-wide workflows.

**Verification:** Full suite: 82 passed, 5 opt-in live tests skipped. Ruff passed. Repository documentation validation passed for 6 skills and 32 Brain notes; `git diff --check` passed. No live API calls were made for this change.

**Change for next stage:** Review and commit the refactor and Sid-scoped Brain updates through a PR; keep shared project documentation outside Sid's contributor folder unchanged.

Related: [[brain/sid/projects/youtube-mcp-discovery]], [[brain/sid/resources/youtube-mcp-uml]], [[brain/sid/resources/youtube-mcp-data-flow]], [[brain/sid/resources/youtube-mcp-use-cases]], [[brain/sid/resources/youtube-mcp-requirements#FR-1|FR-1]], [[brain/sid/resources/youtube-mcp-requirements#FR-2|FR-2]].

## 2026-11-30 — Commit 6: assemble MCP UI

**Commit:** `804095f` — `feat: add local browser UI`.

**Goal:** Sync the contributor branch with the latest `main`, expose the integrated MCP tools through a local browser UI, and keep playlist writes behind the existing review-and-confirm safeguards.

**Worked:** Fast-forwarded `siddharth` to `origin/main` at `3343e30`, which includes the implemented FR-1–FR-7 tools. Added a separate local UI service and browser forms for discovery, recommendations, engagement, playlist preview/creation, and video/playlist analysis. The UI invokes allowlisted tools through MCP Streamable HTTP, serves on loopback port 8081, and requires a reviewed preview plus a separate confirmation control before playlist creation. Updated the README, architecture, API reference, release checklist, test plan, and Sid notes.

**Did not work:** The initial Docker image build could not run because Docker Desktop's daemon was not active. The first OAuth attempt also found only `.gitkeep` in `/run/secrets`; after Sid added the private client JSON and completed the write-scope callback, the playlist create result was not confirmed. The host package build could not start because `setuptools.build_meta` is unavailable in the host Python environment. The full test suite and other OAuth UI paths remain unverified.

**Verification:** Python syntax, `docker compose config --quiet`, HTML parsing (eight tool forms), JavaScript syntax, repository docs validation (6 skills and 35 Brain notes), and `git diff --check` passed. Sid built and started the Compose stack; app/UI were running and PostgreSQL was healthy. The UI reached a playlist-create tool call and Google completed its write-scope callback, but no playlist result was reported. No automated suite was run.

OAuth follow-up: updated the README and UI with the expected private credential path and consent command. No credential values or contents were copied into the Brain.

**Change for next stage:** Start Docker Desktop, build and run the Compose stack, verify the UI can call MCP tools, and walk the OAuth and confirmed playlist paths before submitting the changes through a PR.

## 2026-11-30 — Commit 7: fix UI lint

**Commit:** `fab5428` — `fix: resolve Ruff line length errors in UI`.

**Worked:** Split the long Content-Security-Policy value and gateway error message across lines without changing behavior. Ruff and `git diff --check` passed.

**Did not work:** No issue or PR ID was supplied for this fix.

**Change for next stage:** Keep CI lint checks green and include all UI smoke paths in local verification.

## 2026-12-04 — Commit 8: skill checks and Stage 2 review

**Commit:** `8cabd1a` — `added a few tests and secondbrain updates`.

**Worked:** Moved the Brain workflow skills to `skills/brain/` with compatibility symlinks, added validator checks and unit tests for skills/ADR citations/design artifacts, corrected local-check and playlist skill guidance, and added the Stage 2 review. The suite passed 119 tests with five opt-in live tests skipped; Ruff and documentation validation passed.

**Did not work:** The isolated package build could not resolve PyPI, Docker service checks were unavailable, and live API checks were not opted in.

**Change for next stage:** Add system-path and docs entry points for feature delivery while keeping this contribution log aligned with commits.

## 2026-12-04 — Commit 9: remove test-file trailing line

**Commit:** `cc3633d` — `fixed whitespace error`.

**Worked:** Removed the extra blank line at EOF from the repository docs test. Ruff, `git diff --check`, and the five targeted tests passed.

**Did not work:** No product issue; CI correctly rejected the whitespace-only formatting defect.

**Change for next stage:** Keep whitespace checks in the final local verification.

## 2026-12-04 — Commit 10: Stage 3 tests, docs, and report

**Scope:** Add a testing guide and canonical defect log, add offline MCP system tests for FR-4/FR-5 alongside existing FR-1/FR-2/FR-3 MCP tests, add isolated PostgreSQL quota-ledger integration tests, refresh traceability, record my Stage 3 review, and complete the software engineering report in LaTeX.

**Commit message:** `test: complete Stage 3 tests and report`.

**Worked:** The full suite with the disposable PostgreSQL database passed 130 tests with five opt-in live tests skipped; all four system tests and all three PostgreSQL reservation/settlement, atomicity, and concurrency tests passed. A later default run passed 127 tests and skipped eight (the five live tests and three PostgreSQL tests, both opt-in). Ruff, repository validation (6 skills and 37 Brain notes), Compose configuration, and `git diff --check` passed. CI now provisions PostgreSQL for these integration tests. I completed `docs/se-report.tex`, revised the narration to first person, changed my contributor label to Siddharth, removed Section 10, and confirmed that the LaTeX document compiles successfully. The user verified the local UI and confirmed that it works.

**Did not work:** Package build remains blocked by missing local `setuptools` and PyPI DNS. No live API requests were made; Gitleaks was not available locally.

**Change next:** After creating the commit, record its hash, then push the change set for PR review. Track the remaining release checks separately.

Related: [[brain/sid/projects/stage-3-review]], [[docs/testing]], [[docs/defects]], [[docs/traceability]].
